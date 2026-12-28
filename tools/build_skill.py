#!/usr/bin/env python3
"""Build the standalone skill (skill/research-harness/) from the plugin's files, so the two cannot drift.
Usage: python3 -I tools/build_skill.py          write the skill
       python3 -I tools/build_skill.py --check  exit 1 if the committed skill differs from a fresh build"""
import filecmp, os, re, shutil, sys, tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN = os.path.join(REPO, "plugins", "agent-research-harness")
OWN = os.path.join(REPO, "tools", "standalone")
OUT = os.path.join(REPO, "skill", "research-harness")


def read(path):
    with open(path) as fh:
        return fh.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        fh.write(text)


def split(text):
    """Return (frontmatter fields, body) of a markdown file."""
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not m:
        raise SystemExit("file has no frontmatter")
    fields = dict(line.split(": ", 1) for line in m.group(1).splitlines() if ": " in line)
    return fields, m.group(2)


def adapt(text):
    text = text.replace("${CLAUDE_PLUGIN_ROOT}", "SKILL_DIR").replace("${CLAUDE_SKILL_DIR}", "SKILL_DIR")
    text = re.sub(r"`/agent-research-harness:([a-z-]+)`", r"the `\1` routine", text)
    left = re.findall(r"CLAUDE_PLUGIN_ROOT|agent-research-harness:", text)
    if left:
        raise SystemExit(f"plugin-only reference left after adapting: {left[0]}")
    return text


def build(out):
    write(os.path.join(out, "SKILL.md"), read(os.path.join(OWN, "SKILL.md")))
    skills = os.path.join(PLUGIN, "skills")
    for name in sorted(os.listdir(skills)):
        own = os.path.join(OWN, "routines", name + ".md")
        if os.path.exists(own):
            text = read(own)
        else:
            fields, body = split(read(os.path.join(skills, name, "SKILL.md")))
            text = f"# {name}\n\nWhen: {fields['description']}\n\n{adapt(body)}"
        write(os.path.join(out, "routines", name + ".md"), text)
    agents = os.path.join(PLUGIN, "agents")
    for name in sorted(os.listdir(agents)):
        fields, body = split(read(os.path.join(agents, name)))
        limits = f"Tools: {fields['tools']}."
        if "disallowedTools" in fields:
            limits += " Read-only: never write or edit a file."
        write(os.path.join(out, "roles", name), f"# {fields['name']}\n\n{limits}\n\n{adapt(body)}")
    for src, dest in (("skills/design-harness/reference", "reference"), ("skills/pilot-run/meters", "meters"),
                      ("skills/init/templates", "templates"), ("scripts", "scripts")):
        for folder, _, files in os.walk(os.path.join(PLUGIN, src)):
            if "__pycache__" in folder:
                continue
            for name in sorted(files):
                path = os.path.join(folder, name)
                rel = os.path.relpath(path, os.path.join(PLUGIN, src))
                target = os.path.join(out, dest, rel)
                if dest == "scripts":
                    os.makedirs(os.path.dirname(target), exist_ok=True)
                    shutil.copyfile(path, target)
                else:
                    write(target, adapt(read(path)))
    write(os.path.join(out, "PLAYBOOK.md"), adapt(read(os.path.join(REPO, "docs", "PLAYBOOK.md"))).replace("The plugin automates", "The skill automates"))
    shutil.copyfile(os.path.join(REPO, "LICENSE"), os.path.join(out, "LICENSE"))


def listing(root):
    return sorted(os.path.relpath(os.path.join(f, n), root) for f, _, ns in os.walk(root) for n in ns
                  if "__pycache__" not in f)


def main():
    if "--check" in sys.argv[1:]:
        with tempfile.TemporaryDirectory() as tmp:
            build(tmp)
            want, have = listing(tmp), listing(OUT) if os.path.isdir(OUT) else []
            diff = sorted(set(want) ^ set(have)) + [r for r in want if r in have and not filecmp.cmp(
                os.path.join(tmp, r), os.path.join(OUT, r), shallow=False)]
        if diff:
            print("standalone skill is out of date; run tools/build_skill.py. Differs: " + ", ".join(diff))
            return 1
        print(f"standalone skill is up to date ({len(want)} files)")
        return 0
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    build(OUT)
    print(f"built {len(listing(OUT))} files in {os.path.relpath(OUT, REPO)}")
    return 0


sys.exit(main())
