# tested_tree_guard.py: run with python scripts/tested_tree_guard.py
"""tested_tree_guard.py - refuse a commit whose content is not the content that was tested.

Two commands:

  python scripts/tested_tree_guard.py record
      Run this right after your tests pass, before `git commit`.
      It snapshots the working tree (tracked files plus untracked files that are
      not ignored) into a git tree object and stores the tree id in
      .git/tested-tree.json together with the test command, if given.

  pre-commit hook id: tested-tree-guard  (see .pre-commit-config.yaml)
      Put it LAST in .pre-commit-config.yaml, after every hook that can modify
      files. At commit time it compares the content that is about to be
      committed with the recorded tree:
        exit 0  same content: the commit is what was tested
        exit 1  different content, or nothing recorded: commit is refused

Options for `record`:
  --cmd "python -m pytest -q"   run this first; record only if it exits 0
  --allow-partial               allow recording while unstaged changes exist
                                (by default record refuses, because pre-commit
                                stashes unstaged changes and tests the working
                                tree, not the index)
"""
import json
import os
import subprocess
import sys
import tempfile
import time


def git(*args, env=None, check=True):
    r = subprocess.run(["git", *args], check=False, capture_output=True, text=True, env=env)
    if check and r.returncode != 0:
        sys.stderr.write(r.stderr)
        raise SystemExit(r.returncode)
    return r.stdout.strip()


def git_dir():
    return git("rev-parse", "--absolute-git-dir")


def record_path():
    return os.path.join(git_dir(), "tested-tree.json")


def index_tree():
    """Tree of what is staged (the index)."""
    return git("write-tree")


def worktree_tree():
    """Tree of the working tree: tracked + untracked-not-ignored files."""
    tmp = tempfile.mkdtemp(prefix="tested-tree-")
    env = dict(os.environ, GIT_INDEX_FILE=os.path.join(tmp, "index"))
    git("add", "-A", env=env)
    return git("write-tree", env=env)


def tree_diff(a, b):
    return git("diff", "--stat", a, b, check=False)


def cmd_record(argv):
    allow_partial = "--allow-partial" in argv
    cmd = None
    if "--cmd" in argv:
        cmd = argv[argv.index("--cmd") + 1]
    staged = index_tree()
    work = worktree_tree()
    if staged != work and not allow_partial:
        print("REFUSED to record: the working tree differs from the index.")
        print("Tests run on the working tree; the commit uses the index.")
        print(tree_diff(staged, work))
        print("Stage everything you tested (git add -A), or pass --allow-partial.")
        return 2
    if cmd:
        print(f"$ {cmd}")
        rc = subprocess.run(cmd, shell=True, check=False).returncode
        if rc != 0:
            print(f"NOT RECORDED: test command exited {rc}")
            return 1
    data = {
        "tree": work,
        "cmd": cmd,
        "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "head": git("rev-parse", "--short", "HEAD", check=False),
    }
    with open(record_path(), "w") as f:
        json.dump(data, f, indent=2)
    print(f"RECORDED tested tree {work[:12]}")
    return 0


def cmd_check(argv):
    path = record_path()
    staged = index_tree()
    work = worktree_tree()
    if not os.path.exists(path):
        print("tested-tree-guard: no tested tree recorded.")
        print("Run the tests, then: python scripts/tested_tree_guard.py record")
        return 1
    with open(path) as f:
        data = json.load(f)
    tested = data["tree"]
    if staged == tested and work == tested:
        print(f"tested-tree-guard: OK, committing the tested tree {tested[:12]}")
        return 0
    print("tested-tree-guard: REFUSED, this commit is not what was tested.")
    print(f"  tested tree:        {tested[:12]}  (recorded {data.get('recorded_at')})")
    print(f"  staged for commit:  {staged[:12]}")
    print(f"  working tree now:   {work[:12]}")
    if staged != tested:
        print("--- tested tree -> staged for commit")
        print(git("diff", tested, staged, check=False))
    if work != staged:
        print("--- staged for commit -> working tree (a hook changed files)")
        print(git("diff", staged, work, check=False))
    print("Read the diff above before doing anything else.")
    print("- If a hook removed or rewrote code, restore the tested content and")
    print("  keep the hook from changing it (mark a side-effect import, or drop")
    print("  --fix from the hook).")
    print("- Re-running the tests and recording again only proves the new content")
    print("  passes the tests you have. It does not prove the hook's change is safe.")
    return 1


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("record", "check"):
        print(__doc__)
        return 2
    if sys.argv[1] == "record":
        return cmd_record(sys.argv[2:])
    return cmd_check(sys.argv[2:])


if __name__ == "__main__":
    raise SystemExit(main())
