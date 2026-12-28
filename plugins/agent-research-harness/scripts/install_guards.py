#!/usr/bin/env python3
"""Install the frozen-file guard and the secret scan as project hooks.
Copies the two guard scripts into PROJECT/.claude/hooks/ and adds PreToolUse entries to
PROJECT/.claude/settings.json. Keeps every existing setting. Safe to run twice.
Usage: python3 -I install_guards.py PROJECT_DIR"""
import json, os, shutil, sys

GUARDS = ("guard_frozen.py", "scan_secrets.py")
MATCHERS = ("Edit|Write|NotebookEdit", "Bash")


def command(name):
    return f'python3 -I "$CLAUDE_PROJECT_DIR/.claude/hooks/{name}"'


def main():
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    root = os.path.abspath(sys.argv[1])
    here = os.path.dirname(os.path.abspath(__file__))
    settings_path = os.path.join(root, ".claude", "settings.json")
    settings = {}
    if os.path.exists(settings_path):
        with open(settings_path) as fh:
            text = fh.read()
        try:
            settings = json.loads(text) if text.strip() else {}
        except json.JSONDecodeError as err:
            print(f"{settings_path} is not valid JSON ({err}); nothing changed", file=sys.stderr)
            return 1
        if not isinstance(settings, dict):
            print(f"{settings_path} is not a JSON object; nothing changed", file=sys.stderr)
            return 1
    groups = settings.setdefault("hooks", {}).setdefault("PreToolUse", [])
    if not isinstance(groups, list):
        print("hooks.PreToolUse is not a list; nothing changed", file=sys.stderr)
        return 1
    present = {(g.get("matcher"), h.get("command")) for g in groups if isinstance(g, dict)
               for h in g.get("hooks", []) if isinstance(h, dict)}
    added = 0
    for matcher in MATCHERS:
        missing = [n for n in GUARDS if (matcher, command(n)) not in present]
        if missing:
            groups.append({"matcher": matcher, "hooks": [{"type": "command", "command": command(n)} for n in missing]})
            added += len(missing)
    hooks_dir = os.path.join(root, ".claude", "hooks")
    os.makedirs(hooks_dir, exist_ok=True)
    for name in GUARDS:
        shutil.copyfile(os.path.join(here, name), os.path.join(hooks_dir, name))
    with open(settings_path, "w") as fh:
        json.dump(settings, fh, indent=2)
        fh.write("\n")
    print(f"guard scripts copied: {len(GUARDS)}; hook entries added: {added}; already present: {len(MATCHERS) * len(GUARDS) - added}")
    print("Hooks are read when a session starts: start a new session, then run the self-test.")
    return 0


sys.exit(main())
