#!/usr/bin/env python3
"""Print a companion timestamp or set up the private board files."""

import argparse
from datetime import datetime
import fcntl
import os
from pathlib import Path
import subprocess


def setup():
    worktrees = subprocess.check_output(["git", "worktree", "list", "--porcelain", "-z"])
    main = Path(os.fsdecode(worktrees.split(b"\0", 1)[0].removeprefix(b"worktree ")))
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
    args = parser.parse_args()
    try:
        print(setup() if args.setup else datetime.now().strftime("%Y-%m-%d %H:%M"))
    except (OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
