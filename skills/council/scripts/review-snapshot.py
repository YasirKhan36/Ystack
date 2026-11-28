#!/usr/bin/env python3
"""Freeze a Council review input or verify that the same input is still current."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile


def git(*args, cwd=None, env=None):
    return subprocess.check_output(["git", *args], cwd=cwd, env=env)


def snapshot(base_ref, paths, expect):
    # Resolve pathspecs from the caller's directory before switching to the root.
    cwd = Path.cwd()
    root = Path(os.fsdecode(git("rev-parse", "--show-toplevel").removesuffix(b"\n")))
    objects = os.fsdecode(git("rev-parse", "--path-format=absolute", "--git-path", "objects").removesuffix(b"\n"))
    head = git("rev-parse", "--verify", "HEAD").decode().strip()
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
        revision = f"{base}:{head}:{tree}"
        if expect is not None:
            if expect != revision:
                raise ValueError("Review input changed. Capture and review a new snapshot.")
            return {"revision": revision, "current": True}

        # Inspect stored link targets before exporting files to a review artifact.
        for entry in git("ls-tree", "-rz", tree, cwd=root, env=env).split(b"\0"):
            if not entry:
                continue
            metadata, relative = entry.split(b"\t", 1)
            mode, _, object_id = metadata.split()
            if relative == b".ystack" or relative.startswith(b".ystack/"):
                raise ValueError("Review snapshot would contain private .ystack content.")
            if mode == b"120000":
                target = os.fsdecode(git("cat-file", "blob", object_id.decode(), cwd=root, env=env))
                parent = Path(os.fsdecode(relative)).parent
                normalized = Path(os.path.normpath(parent / target))
                if normalized.is_absolute() or normalized.parts[:1] == ("..",):
                    raise ValueError(f"Symlink leaves the review snapshot: {os.fsdecode(relative)}")

        # Files and patch only. The reviewer gets no link back to the source Git directory.
        with tempfile.TemporaryDirectory(prefix="ystack-review-export-") as export:
            generated = Path(export)
            sources = generated / "source"
            sources.mkdir()
            git("checkout-index", "--all", "--prefix=" + str(sources) + "/", cwd=root, env=env)
            for path in sources.rglob("*"):
                if path.is_symlink() and not path.resolve().is_relative_to(sources.resolve()):
                    raise ValueError(f"Symlink leaves the review snapshot: {path.relative_to(sources)}")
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
    parser.add_argument("--base", required=True, help="base revision of the review")
    parser.add_argument("--expect", help="verify a previously printed revision instead of exporting")
    parser.add_argument("paths", nargs="*", help="explicit paths to overlay from the working tree, including untracked files")
    args = parser.parse_args()
    try:
        print(json.dumps(snapshot(args.base, args.paths, args.expect)))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
