#!/usr/bin/env python3
"""Copy the project skeleton into a project folder. Never overwrites an existing file.
Usage: python3 -I init_project.py TEMPLATE_DIR PROJECT_DIR [--project NAME] [--owner NAME]"""
import argparse, datetime, os, sys

RENAME = {"dot-claude": ".claude", "gitignore": ".gitignore"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("templates"), ap.add_argument("project_dir")
    ap.add_argument("--project", default=None), ap.add_argument("--owner", default="(not set)")
    a = ap.parse_args()
    dest_root = os.path.abspath(a.project_dir)
    fill = {"{{PROJECT}}": a.project or os.path.basename(dest_root), "{{OWNER}}": a.owner,
            "{{DATE}}": datetime.date.today().isoformat()}
    created, kept = [], []
    for folder, _, files in os.walk(a.templates):
        rel = os.path.relpath(folder, a.templates)
        parts = [] if rel == "." else [RENAME.get(p, p) for p in rel.split(os.sep)]
        for name in sorted(files):
            dest = os.path.join(dest_root, *parts, RENAME.get(name, name))
            shown = os.path.relpath(dest, dest_root)
            if os.path.exists(dest):
                kept.append(shown)
                continue
            with open(os.path.join(folder, name)) as fh:
                text = fh.read()
            for key, value in fill.items():
                text = text.replace(key, value)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, "x") as fh:
                fh.write(text)
            created.append(shown)
    for sub in ("runs/pilots",):
        os.makedirs(os.path.join(dest_root, sub), exist_ok=True)
    print(f"created {len(created)}: " + ", ".join(sorted(created)))
    print(f"already present, left untouched {len(kept)}: " + ", ".join(sorted(kept)))
    return 0


sys.exit(main())
