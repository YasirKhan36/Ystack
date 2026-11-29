#!/usr/bin/env python3
"""Print a companion timestamp, set up the private board files, or update them under a lock."""

import argparse
from datetime import datetime
import fcntl
import os
from pathlib import Path
import subprocess
import tempfile


def main_worktree():
    try:
        worktrees = subprocess.check_output(
            ["git", "worktree", "list", "--porcelain", "-z"], stderr=subprocess.PIPE
        )
    except subprocess.CalledProcessError as error:
        raise OSError("companion-board.py requires a Git repository with a non-bare main worktree") from error
    stanzas = worktrees.split(b"\0\0")
    first = [line for line in stanzas[0].split(b"\0") if line] if stanzas else []
    if not first or not first[0].startswith(b"worktree "):
        raise OSError("Could not determine the main Git worktree")
    if b"bare" in first[1:]:
        raise OSError("Bare-repository layouts are not supported; companion requires a non-bare main worktree")
    return Path(os.fsdecode(first[0].removeprefix(b"worktree ")))


def stamp():
    return datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %z")


def update(expect, replace, timeline):
    """Replace one exact span of the board and append a timeline entry, all under one lock."""
    if timeline is not None:
        cleaned = timeline.strip()
        if "\n" in cleaned or "\r" in cleaned:
            raise ValueError("--timeline entry must be a single line (no CR or LF)")
        timeline = cleaned
    board = main_worktree() / ".ystack"
    path, log = board / "companion.md", board / "timeline-companion.md"
    for item in (path, log):
        if item.is_symlink() or not item.is_file():
            raise OSError(f"{item} is missing; run --setup first")
    lock = os.open(board / "companion.lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX)
        text = path.read_text()
        if expect is not None:
            count = text.count(expect)
            if count != 1:
                raise LookupError(f"expected text found {count} times; re-read the board and retry if the change still applies")
            text = text.replace(expect, replace)
            fd, temp = tempfile.mkstemp(dir=board, prefix=".companion.", suffix=".md")
            try:
                with os.fdopen(fd, "w") as file:
                    file.write(text)
                    file.flush()
                    os.fsync(file.fileno())
                os.replace(temp, path)
            except BaseException:
                Path(temp).unlink(missing_ok=True)
                raise
        if timeline:
            with log.open("a") as file:
                file.write(f"- {stamp()} · {timeline.strip()}\n")
    finally:
        os.close(lock)


def setup():
    main = main_worktree()
    exclude = subprocess.check_output(
        ["git", "-C", main, "rev-parse", "--git-path", "info/exclude"]
    )
    exclude = main / os.fsdecode(exclude.removesuffix(b"\n"))

    board = main / ".ystack"
    if board.is_symlink():
        raise OSError(f"{board} is a symlink")
    tracked = subprocess.check_output(["git", "-C", main, "ls-files", "-z", "--", ".ystack"])
    if tracked:
        paths = ", ".join(repr(os.fsdecode(path)) for path in tracked.rstrip(b"\0").split(b"\0"))
        raise OSError(f"Companion setup requires private files outside the Git index. Tracked or staged: {paths}")
    if board.exists() and not board.is_dir():
        raise OSError(f"{board} is not a directory")
    names = ("companion.md", "timeline-companion.md")
    for name in names:
        path = board / name
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise OSError(f"{path} must be a regular file")
    exclude.parent.mkdir(parents=True, exist_ok=True)
    with exclude.open("a+b") as file:
        fcntl.flock(file, fcntl.LOCK_EX)
        file.seek(0)
        current = file.read()
        if b".ystack/" not in current.splitlines():
            if current and not current.endswith(b"\n"):
                file.write(b"\n")
            file.write(b".ystack/\n")
            file.flush()
        for name in names:
            ignored = subprocess.run(
                ["git", "-C", main, "check-ignore", "-q", "--", ".ystack/" + name],
                check=False,
            )
            if ignored.returncode:
                if file.tell() != len(current):
                    file.truncate(len(current))
                raise OSError(f"Git does not ignore .ystack/{name}; check your ignore rules")

    board.mkdir(mode=0o700, exist_ok=True)
    os.chmod(board, 0o700)
    for name in names:
        fd = os.open(board / name, os.O_CREAT | os.O_APPEND | os.O_WRONLY | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
        try:
            os.fchmod(fd, 0o600)
        finally:
            os.close(fd)
    return board


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--setup", action="store_true", help="prepare the files in the main Git worktree and print their directory")
    parser.add_argument("--expect", help="exact board text to replace; it must appear once")
    parser.add_argument("--replace", help="replacement for --expect")
    parser.add_argument("--timeline", help="timeline entry to append after the timestamp, such as '[api] · <thread> · took the role'")
    args = parser.parse_args()
    if (args.expect is None) != (args.replace is None):
        parser.error("--expect and --replace go together")
    try:
        if args.setup:
            print(setup())
        elif args.expect is not None or args.timeline:
            update(args.expect, args.replace, args.timeline)
        else:
            print(stamp())
    except LookupError as error:
        parser.exit(3, f"{parser.prog}: {error}\n")
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
