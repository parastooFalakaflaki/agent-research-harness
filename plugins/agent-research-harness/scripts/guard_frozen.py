#!/usr/bin/env python3
"""PreToolUse hook: block changes to files listed in <project>/.claude/frozen.txt. Exit code 2 blocks.

Does nothing in a project that has no frozen list, so the plugin is safe to leave enabled everywhere.
Edit, Write and NotebookEdit are checked exactly. Bash is checked by a heuristic (a command that names a
frozen path together with something that writes); it is a tripwire, not a sandbox.
"""
import fnmatch, json, os, re, shlex, sys

LIST = os.path.join(".claude", "frozen.txt")
WRITERS = re.compile(r"(>>?|\btee\b|\bsed\s+(-[a-zA-Z]*i|--in-place)|\brm\b|\bmv\b|\bcp\b|\btruncate\b|\bdd\b|\bchmod\b|"
                     r"\bgit\s+(checkout|restore|rm|mv|apply|stash)\b|\bpatch\b|\bln\b|open\([^)]*['\"][wax+]|write_text|write_bytes)")


def patterns(root):
    path = os.path.join(root, LIST)
    if not os.path.exists(path):
        return None
    with open(path) as fh:
        return [l.strip() for l in fh if l.strip() and not l.lstrip().startswith("#")]


def rel(root, target):
    return os.path.relpath(os.path.realpath(os.path.join(root, target)), os.path.realpath(root))


def frozen_match(path, pats):
    if path == LIST:
        return "the frozen list itself"
    return next((p for p in pats if fnmatch.fnmatch(path, p)), None)


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return 0
    root = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd()
    pats = patterns(root)
    if pats is None:
        return 0
    inp = data.get("tool_input") or {}
    if data.get("tool_name") == "Bash":
        cmd = inp.get("command", "")
        if not WRITERS.search(cmd):
            return 0
        try:
            words = shlex.split(cmd, posix=True)
        except ValueError:
            words = cmd.split()
        for w in words:
            w = w.strip("'\";,()")
            if not w or w.startswith("-"):
                continue
            hit = frozen_match(rel(root, w), pats)
            if hit:
                print(f"Blocked: this command names {w}, which is frozen ({hit}), and looks like it writes. "
                      "A frozen file changes only after the owner's decision is recorded in docs/LAB_LOG.md, "
                      "and the owner edits .claude/frozen.txt.", file=sys.stderr)
                return 2
        return 0
    target = inp.get("file_path") or inp.get("notebook_path")
    if not target:
        return 0
    hit = frozen_match(rel(root, target), pats)
    if hit:
        print(f"Blocked: {rel(root, target)} is frozen ({hit}). Changing it needs the owner's decision recorded in "
              "docs/LAB_LOG.md first; the owner then edits .claude/frozen.txt. Do not work around this.", file=sys.stderr)
        return 2
    return 0


sys.exit(main())
