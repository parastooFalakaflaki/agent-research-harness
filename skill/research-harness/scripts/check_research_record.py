#!/usr/bin/env python3
"""Audit the structure of a research record. Exit 1 if anything is wrong.

Usage: python3 -I check_research_record.py PROJECT_DIR [--runs runs] [--depth 2]

Checks:
  1. docs/research/README.md exists and has the required sections (it must stand on its own).
  2. Every experiment page has the template's sections in order, a valid status and an 'As of' line.
  3. Every experiment page is in the front page's table, and every table entry has a page.
  4. Every project path cited in a page (in backticks or a link) exists.
  5. Every run folder or file under --runs, down to --depth levels, is named in some experiment page.

It checks structure and traceability, not truth: whether the numbers are right is the results-verifier's job."""
import argparse, json, os, re, sys

FRONT = ["The question", "State now", "Against expectation", "How to pick this up", "How the solution works",
         "Experiments", "Spend", "Decisions", "Terms", "Open issues and unverified"]
PAGE = ["Question", "Design", "Runs", "Against expectation", "Results", "Interpretation", "Limits and unverified",
        "Reproduce", "Next"]
STATUS = {"planned", "running", "done", "superseded", "abandoned"}
EXP = re.compile(r"^EXP-\d{3}-[a-z0-9-]+\.md$")


def headings(text):
    return [m.group(1).strip() for m in re.finditer(r"^## +(.+?)\s*$", text, re.M)]


def cited_paths(text, root):
    """Backticked strings and link targets whose first component is a real top-level entry of the project."""
    tops = set(os.listdir(root))
    found = set()
    for raw in re.findall(r"`([^`\n]+)`", text) + re.findall(r"\]\(([^)\s]+)\)", text):
        s = raw.strip().split("#")[0]
        s = re.sub(r":\d+(-\d+)?$", "", s)                       # file:line
        if not s or s.startswith(("http://", "https://", "/", "~", "-", "$")) or " " in s or "*" in s or "<" in s:
            continue
        first = s.split("/")[0]
        if first in tops and ("/" in s or os.path.isfile(os.path.join(root, s))):
            found.add(s.rstrip("/"))
    return found


def run_entries(root, runs, depth):
    base = os.path.join(root, runs)
    out = []
    if not os.path.isdir(base):
        return out
    for group in sorted(os.listdir(base)):
        gpath = os.path.join(base, group)
        if group.startswith("."):
            continue
        if depth < 2 or not os.path.isdir(gpath):
            out.append(os.path.join(runs, group))
            continue
        for name in sorted(os.listdir(gpath)):
            if not name.startswith("."):
                out.append(os.path.join(runs, group, name))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project"), ap.add_argument("--runs", default="runs"), ap.add_argument("--depth", type=int, default=2)
    a = ap.parse_args()
    root = os.path.abspath(a.project)
    rec = os.path.join(root, "docs", "research")
    problems = []
    front_path = os.path.join(rec, "README.md")
    if not os.path.isfile(front_path):
        print(json.dumps({"result": "FAIL", "problems": ["docs/research/README.md does not exist"]}, indent=1))
        return 1
    with open(front_path) as fh:
        front = fh.read()
    have = headings(front)
    for h in FRONT:
        if h not in have:
            problems.append(f"front page: missing section '{h}'")
    exp_dir = os.path.join(rec, "experiments")
    pages = sorted(f for f in os.listdir(exp_dir) if f.endswith(".md") and not f.startswith("_")) if os.path.isdir(exp_dir) else []
    texts = {"README.md": front}
    statuses = {}
    for f in pages:
        with open(os.path.join(exp_dir, f)) as fh:
            text = fh.read()
        texts[f] = text
        if not EXP.match(f):
            problems.append(f"{f}: name should look like EXP-001-short-name.md")
        got = [h for h in headings(text) if h in PAGE]
        if got != PAGE:
            missing = [h for h in PAGE if h not in got]
            problems.append(f"{f}: " + (f"missing sections {missing}" if missing else "sections out of order"))
        m = re.search(r"^\*\*Status:\*\*\s*([a-z]+)\s*$", text, re.M)
        if not m or m.group(1) not in STATUS:
            problems.append(f"{f}: status line must be one of {sorted(STATUS)}")
        else:
            statuses[f] = m.group(1)
        if not re.search(r"^\*\*As of:\*\*\s*\S", text, re.M):
            problems.append(f"{f}: no '**As of:**' line saying when the page was last true")
        exp_id = f[:7]
        if not re.search(r"^\|\s*\[?" + re.escape(exp_id) + r"\b.*" + re.escape(f), front, re.M):
            problems.append(f"{f}: not in the front page's experiment table (a row starting with {exp_id} that links the page)")
    for m in re.finditer(r"experiments/(EXP-\d{3}-[a-z0-9-]+\.md)", front):
        if m.group(1) not in pages:
            problems.append(f"front page lists {m.group(1)}, which does not exist")
    missing_paths = 0
    for name, text in texts.items():
        for p in sorted(cited_paths(text, root)):
            if not os.path.exists(os.path.join(root, p)):
                missing_paths += 1
                problems.append(f"{name}: cites `{p}`, which does not exist")
    page_text = "\n".join(t for n, t in texts.items() if n != "README.md")
    entries = run_entries(root, a.runs, a.depth)
    uncovered = [e for e in entries if e not in page_text and os.path.basename(e) not in page_text]
    for e in uncovered:
        problems.append(f"run record `{e}` is not mentioned in any experiment page")
    gaps = sum(t.lower().count("not recorded") for t in texts.values())
    print(json.dumps({"experiment_pages": len(pages), "by_status": {s: list(statuses.values()).count(s) for s in sorted(set(statuses.values()))},
                      "run_records": len(entries), "run_records_covered": len(entries) - len(uncovered),
                      "cited_paths_missing": missing_paths, "not_recorded_gaps": gaps,
                      "problems": problems, "result": "PASS" if not problems else "FAIL"}, indent=1))
    return 0 if not problems else 1


sys.exit(main())
