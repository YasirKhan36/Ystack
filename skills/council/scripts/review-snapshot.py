#!/usr/bin/env python3
"""Freeze a Council review input or verify that the same input is still current."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


def git(*args, cwd=None, env=None):
    return subprocess.check_output(["git", *args], cwd=cwd, env=env)


def _read_exact(stream, size):
    chunks = []
    remaining = size
    while remaining > 0:
        chunk = stream.read(min(remaining, 65536))
        if not chunk:
            raise ValueError("Unexpected EOF from git cat-file --batch")
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


def _stream_exact(stream, size, output):
    remaining = size
    while remaining > 0:
        chunk = stream.read(min(remaining, 65536))
        if not chunk:
            raise ValueError("Unexpected EOF from git cat-file --batch")
        output.write(chunk)
        remaining -= len(chunk)


def export_tree(tree, sources, root, env):
    links = []
    entries = []
    for entry in git("ls-tree", "-rz", tree, cwd=root, env=env).split(b"\0"):
        if not entry:
            continue
        metadata, relative = entry.split(b"\t", 1)
        mode, _, object_id = metadata.split()
        entries.append((mode, object_id, Path(os.fsdecode(relative))))

    batch = subprocess.Popen(
        ["git", "cat-file", "--batch"],
        cwd=root, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
    )
    try:
        for mode, object_id, relative in entries:
            path = sources / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            if mode == b"160000":
                # As with checkout-index, a submodule is an empty directory.
                path.mkdir()
                continue
            batch.stdin.write(object_id + b"\n")
            batch.stdin.flush()
            header = batch.stdout.readline()
            parts = header.rstrip(b"\r\n").split()
            if len(parts) < 3 or parts[1] != b"blob":
                raise ValueError(f"Could not read git blob {object_id.decode()}: {header.decode(errors='replace').strip()}")
            size = int(parts[2])
            if mode == b"120000":
                target = os.fsdecode(_read_exact(batch.stdout, size))
                if batch.stdout.read(1) != b"\n":
                    raise ValueError("Malformed git cat-file --batch terminator")
                normalized = Path(os.path.normpath(relative.parent / target))
                if normalized.is_absolute() or normalized.parts[:1] == ("..",):
                    raise ValueError(f"Symlink leaves the review snapshot: {relative}")
                links.append((path, target))
            else:
                with path.open("xb") as output:
                    _stream_exact(batch.stdout, size, output)
                if batch.stdout.read(1) != b"\n":
                    raise ValueError("Malformed git cat-file --batch terminator")
                path.chmod(int(mode, 8) & 0o777)
    finally:
        if batch.stdin:
            batch.stdin.close()
        if batch.stdout:
            batch.stdout.close()
        rc = batch.wait()
    if rc != 0:
        raise ValueError(f"git cat-file --batch exited {rc}")

    # Finish writing files before introducing paths that could follow symlinks.
    for path, target in links:
        path.symlink_to(target)
    for path, _ in links:
        if not path.resolve().is_relative_to(sources.resolve()):
            raise ValueError(f"Symlink leaves the review snapshot: {path.relative_to(sources)}")


def cleanup_snapshot(target_str):
    target = Path(target_str)
    if target.is_symlink():
        raise ValueError(f"Refusing to remove symlink: {target}")
    if not target.exists():
        return {"cleaned": str(target), "existed": False}
    if not target.is_dir():
        raise ValueError(f"Refusing to remove non-directory: {target}")
    resolved = target.resolve()
    temp_root = Path(tempfile.gettempdir()).resolve()
    if resolved.parent != temp_root or not resolved.name.startswith("ystack-review-"):
        raise ValueError(f"Refusing to remove path outside temporary review snapshots: {target}")
    if not (resolved / "source").is_dir() or not (resolved / "review.diff").is_file():
        raise ValueError(f"Path does not look like a review snapshot directory: {target}")
    shutil.rmtree(resolved)
    return {"cleaned": str(resolved), "existed": True}


def snapshot(base_ref, head_ref, paths, expect):
    # Resolve pathspecs from the caller's directory before switching to the root.
    cwd = Path.cwd()
    root = Path(os.fsdecode(git("rev-parse", "--show-toplevel").removesuffix(b"\n")))
    objects = os.fsdecode(git("rev-parse", "--path-format=absolute", "--git-path", "objects").removesuffix(b"\n"))
    head = git("rev-parse", "--verify", "--end-of-options", (head_ref or "HEAD") + "^{commit}").decode().strip()
    base = git("rev-parse", "--verify", "--end-of-options", base_ref + "^{commit}").decode().strip()
    with tempfile.TemporaryDirectory(prefix="ystack-review-objects-") as directory:
        scratch = Path(directory)
        (scratch / "objects").mkdir()
        env = dict(os.environ, GIT_INDEX_FILE=str(scratch / "index"), GIT_OBJECT_DIRECTORY=str(scratch / "objects"))
        alternates = [objects, env.get("GIT_ALTERNATE_OBJECT_DIRECTORIES")]
        env["GIT_ALTERNATE_OBJECT_DIRECTORIES"] = os.pathsep.join(value for value in alternates if value)

        git("read-tree", head, cwd=root, env=env)
        if paths:
            git("add", "-A", "--", *paths, cwd=cwd, env=env)
        tree = git("write-tree", cwd=root, env=env).decode().strip()
        for side in (base, head, tree):
            if git("ls-tree", "-z", side, "--", ".ystack", cwd=root, env=env):
                raise ValueError("Review snapshot would contain private .ystack content.")
        revision = f"{base}:{head}:{tree}"
        if expect is not None:
            if expect != revision:
                raise ValueError("Review input changed. Capture and review a new snapshot.")
            return {"revision": revision, "current": True}

        # Files and patch only. The reviewer gets no link back to the source Git directory.
        with tempfile.TemporaryDirectory(prefix="ystack-review-export-") as export:
            generated = Path(export)
            sources = generated / "source"
            sources.mkdir()
            export_tree(tree, sources, root, env)
            (generated / "review.diff").write_bytes(
                git("diff", "--binary", "--no-ext-diff", "--no-textconv", base, tree, "--", cwd=root, env=env)
            )
            destination = Path(tempfile.mkdtemp(prefix="ystack-review-"))
            sources.rename(destination / "source")
            (generated / "review.diff").rename(destination / "review.diff")
        return {
            "revision": revision,
            "source": str(destination / "source"),
            "diff": str(destination / "review.diff"),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="base revision of the review")
    parser.add_argument("--head", help="committed head to snapshot instead of local HEAD")
    parser.add_argument("--expect", help="verify a previously printed revision instead of exporting")
    parser.add_argument("--cleanup", help="remove a temporary ystack-review-* snapshot directory after review finishes")
    parser.add_argument("paths", nargs="*", help="explicit paths to overlay from the working tree, including untracked files")
    args = parser.parse_args()
    if args.cleanup:
        if args.base or args.head or args.expect or args.paths:
            parser.error("--cleanup cannot be combined with snapshot options")
        try:
            print(json.dumps(cleanup_snapshot(args.cleanup)))
        except (OSError, ValueError) as error:
            parser.exit(1, f"{parser.prog}: {error}\n")
        return
    if not args.base:
        parser.error("--base is required unless --cleanup is used")
    if args.head and args.paths:
        parser.error("--head cannot be combined with working-tree paths")
    try:
        print(json.dumps(snapshot(args.base, args.head, args.paths, args.expect)))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
