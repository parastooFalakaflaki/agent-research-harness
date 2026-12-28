#!/usr/bin/env python3
"""PreToolUse hook: block writing a credential into a file or a shell command, and block commits whose
staged changes hold one or include a .env file. Exit code 2 blocks. If the scan itself fails, it blocks."""
import json, os, re, subprocess, sys

PATTERNS = [
    ("GitHub token", r"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}"),
    ("Hugging Face token", r"\bhf_[A-Za-z0-9]{30,}"),
    ("API key (sk-)", r"\bsk-[A-Za-z0-9_-]{20,}"),
    ("AWS access key", r"\b(AKIA|ASIA)[0-9A-Z]{16}\b"),
    ("Google API key", r"\bAIza[0-9A-Za-z_-]{35}\b"),
    ("Slack token", r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    ("private key", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    ("credential in URL", r"https?://[^/\s:@]+:[^/\s:@]{8,}@"),
]


def find(text):
    return [name for name, pat in PATTERNS if re.search(pat, text or "")]


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return 0
    tool, inp = data.get("tool_name", ""), data.get("tool_input") or {}
    if tool == "Bash":
        cmd = inp.get("command", "")
        hits = find(cmd)
        if re.search(r"\bgit\b.*\b(commit|push)\b", cmd):
            root = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd()
            try:
                inside = subprocess.run(["git", "rev-parse", "--is-inside-work-tree"], cwd=root, capture_output=True, text=True, timeout=20)
                if inside.returncode == 0:
                    diff = subprocess.run(["git", "diff", "--cached", "-U0"], cwd=root, capture_output=True, text=True, timeout=30).stdout
                    hits += find("\n".join(l for l in diff.splitlines() if l.startswith("+")))
                    names = subprocess.run(["git", "diff", "--cached", "--name-only"], cwd=root, capture_output=True, text=True, timeout=20).stdout.splitlines()
                    if any(os.path.basename(n) == ".env" or os.path.basename(n).startswith(".env.") for n in names):
                        hits.append(".env file staged")
            except (OSError, subprocess.SubprocessError) as exc:   # a scanner that cannot run must block, not pass
                print(f"Blocked: secret scan could not run ({exc}).", file=sys.stderr)
                return 2
    else:
        hits = find(" ".join(str(inp.get(k, "")) for k in ("content", "new_string", "new_source")))
    if hits:
        print("Blocked: this looks like a credential (" + ", ".join(sorted(set(hits))) + "). Keep secrets in .env "
              "(mode 600, never committed) or the provider's secret store.", file=sys.stderr)
        return 2
    return 0


sys.exit(main())
