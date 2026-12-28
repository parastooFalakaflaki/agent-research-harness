#!/usr/bin/env python3
"""Exact-track pass test: compare two JSONL run records item by item.

Usage: python3 -I compare_outputs.py REFERENCE.jsonl CANDIDATE.jsonl --key scene,clip,mode --field pred [--tol 0]

Items are matched on the key fields. Reports identical, different, and missing on each side.
Exit 0 only if every reference item is present in the candidate and identical (within --tol for numbers),
and the candidate has no extra items. --tol must be decided before looking at the differences."""
import argparse, json, sys


def load(path, keys):
    rows, dup = {}, 0
    with open(path) as fh:
        for n, line in enumerate(fh, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            missing = [k for k in keys if k not in row]
            if missing:
                sys.exit(f"{path}:{n}: no key field {missing}")
            k = tuple(json.dumps(row[x], sort_keys=True) for x in keys)
            dup += k in rows
            rows[k] = row
    return rows, dup


def max_diff(a, b, tol):
    """Largest numeric difference, or None if the values differ in structure or in a non-numeric leaf."""
    if isinstance(a, bool) or isinstance(b, bool):
        return 0.0 if a is b else None
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if a != a or b != b:                      # NaN equals only NaN
            return 0.0 if (a != a and b != b) else None
        return abs(a - b)
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        worst = 0.0
        for x, y in zip(a, b):
            d = max_diff(x, y, tol)
            if d is None:
                return None
            worst = max(worst, d)
        return worst
    if isinstance(a, dict) and isinstance(b, dict) and a.keys() == b.keys():
        return max_diff([a[k] for k in sorted(a)], [b[k] for k in sorted(a)], tol)
    return 0.0 if a == b else None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("reference"), ap.add_argument("candidate")
    ap.add_argument("--key", required=True, help="comma-separated fields that identify an item")
    ap.add_argument("--field", required=True, help="comma-separated output fields to compare")
    ap.add_argument("--tol", type=float, default=0.0)
    a = ap.parse_args()
    keys, fields = a.key.split(","), a.field.split(",")
    ref, dup_r = load(a.reference, keys)
    cand, dup_c = load(a.candidate, keys)
    identical = different = 0
    worst, examples = 0.0, []
    for k, row in ref.items():
        if k not in cand:
            continue
        bad = False
        for f in fields:
            if f not in row or f not in cand[k]:
                bad = True
                continue
            d = max_diff(row[f], cand[k][f], a.tol)
            if d is None or d > a.tol:
                bad = True
            if d is not None:
                worst = max(worst, d)
        identical += not bad
        different += bad
        if bad and len(examples) < 5:
            examples.append(k)
    only_ref = len(ref.keys() - cand.keys())
    only_cand = len(cand.keys() - ref.keys())
    ok = different == 0 and only_ref == 0 and only_cand == 0 and dup_r == 0 and dup_c == 0 and len(ref) > 0
    print(json.dumps({"reference_items": len(ref), "candidate_items": len(cand), "identical": identical,
                      "different": different, "missing_from_candidate": only_ref, "extra_in_candidate": only_cand,
                      "duplicate_keys": dup_r + dup_c, "largest_numeric_difference": worst, "tolerance": a.tol,
                      "first_different": [list(map(json.loads, k)) for k in examples],
                      "result": "PASS" if ok else "FAIL"}, indent=1))
    return 0 if ok else 1


sys.exit(main())
