#!/usr/bin/env python3
"""List every arXiv identifier in the given files and confirm each exists. Prints the real title.
Usage: python3 -I scripts/check_arxiv_ids.py FILE [FILE ...]   Exit 1 if any identifier is not found."""
import re, sys, time, urllib.request, xml.etree.ElementTree as ET

ID = re.compile(r"(?<![\d.])(\d{4}\.\d{4,5})(?:v\d+)?(?![\d])")
NS = {"a": "http://www.w3.org/2005/Atom"}

def lookup(ids):
    url = "https://export.arxiv.org/api/query?max_results=%d&id_list=%s" % (len(ids), ",".join(ids))
    req = urllib.request.Request(url, headers={"User-Agent": "citation-check/1.0"})
    root = ET.fromstring(urllib.request.urlopen(req, timeout=30).read())
    found = {}
    for e in root.findall("a:entry", NS):
        eid = (e.findtext("a:id", "", NS).rsplit("/", 1)[-1]).split("v")[0]
        title = " ".join((e.findtext("a:title", "", NS) or "").split())
        if title and title.lower() != "error":
            found[eid] = (title, (e.findtext("a:published", "", NS) or "")[:10])
    return found

def main(paths):
    ids = []
    for p in paths:
        for m in ID.finditer(open(p, encoding="utf-8", errors="replace").read()):
            if m.group(1) not in ids:
                ids.append(m.group(1))
    if not ids:
        print("no arXiv identifiers found"); return 0
    found = {}
    for i in range(0, len(ids), 20):
        found.update(lookup(ids[i:i + 20])); time.sleep(3)
    missing = 0
    for i in ids:
        if i in found:
            print(f"FOUND    {i}  {found[i][1]}  {found[i][0]}")
        else:
            missing += 1; print(f"MISSING  {i}  no such paper on arXiv")
    print(f"{len(ids)} identifiers, {missing} missing")
    return 1 if missing else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
