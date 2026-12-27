#!/usr/bin/env python3
"""Solution for misc-easy-git-history ("Repo").

Removing a file in a new commit does not remove it from history: every version
of every file is still a blob in `.git`, reachable from an older commit. The
only way to actually purge it is to rewrite history and expire the reflogs and
packs (`git filter-repo`, then `git gc --prune=now`).

The solver walks the history with `git log -p` and then greps every blob, which
is what a reviewer does with a leaked repository. Doing it at the object level
(no checkout, no working tree) is both faster and safer.

Usage:  python3 solution/solve.py [--repo dist/paperdesk-repo]
"""
import argparse
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FLAG_RE = re.compile(r"rectf26\{[^}]+\}")


def git(repo, *args, **kw):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True,
                          text=True, timeout=120, **kw)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=str(ROOT / "dist" / "paperdesk-repo"))
    a = ap.parse_args()
    repo = pathlib.Path(a.repo)

    log = git(repo, "log", "--all", "--oneline", "--name-status")
    print("[*] history:")
    for line in log.stdout.strip().splitlines()[:12]:
        print("   ", line)

    # every blob ever added, including the deleted one
    revs = git(repo, "rev-list", "--all", "--objects").stdout.splitlines()
    for line in revs:
        sha, _, name = line.partition(" ")
        if not name or not name.endswith("deploy-token"):
            continue
        blob = git(repo, "cat-file", "-p", sha)
        print(f"[*] blob {sha} ({name}): {blob.stdout.strip()!r}")
        m = FLAG_RE.search(blob.stdout)
        if m:
            print("[*] the file was deleted in a later commit, not removed from history")
            print(m.group(0))
            print(m.group(0))
            return 0
    print("[-] no flag in the object database")
    return 1


if __name__ == "__main__":
    sys.exit(main())
