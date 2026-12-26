#!/usr/bin/env python3
"""Scored-track pass test.

Each run is a JSONL file with one row per item: an id field and a numeric score field. Rows with a null or
absent score count as failed items, never as zero.

  floor    python3 -I noise_floor.py floor RUN1 RUN2 RUN3 ... [--id id] [--score score]
           Spread of the overall score across repeat runs of the SAME pipeline.

  compare  python3 -I noise_floor.py compare --reference R1 R2 R3 --candidate C1 [C2 ...] --margin 0.02
           Exit 0 only if: the candidate's mean score is no more than --margin below the reference's,
           the candidate has no more failed items than the worst reference run, and both cover the same items.
           The margin is the owner's decision, written down before the run.

The noise floor here is the sample standard deviation of the per-run mean score, with the observed range
alongside. With few repeats it is a rough figure; the repeat count is always printed next to it."""
import argparse, json, statistics, sys


def load(path, id_field, score_field):
    scores, failed = {}, set()
    with open(path) as fh:
        for n, line in enumerate(fh, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            if id_field not in row:
                sys.exit(f"{path}:{n}: no '{id_field}' field")
            key = json.dumps(row[id_field], sort_keys=True)
            value = row.get(score_field)
            if isinstance(value, bool):
                value = float(value)
            if isinstance(value, (int, float)) and value == value:
                scores[key] = float(value)
            else:
                failed.add(key)
    return scores, failed


def summarise(paths, id_field, score_field):
    runs = [load(p, id_field, score_field) for p in paths]
    for p, (s, _) in zip(paths, runs):
        if not s:
            sys.exit(f"{p}: no scored items")
    means = [statistics.fmean(s.values()) for s, _ in runs]
    return {"runs": len(runs), "items_scored": [len(s) for s, _ in runs], "items_failed": [len(f) for _, f in runs],
            "run_means": means, "mean": statistics.fmean(means),
            "sd_of_run_means": statistics.stdev(means) if len(means) > 1 else None,
            "range": max(means) - min(means),
            "items": [sorted(set(s) | f) for s, f in runs]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("floor"); f.add_argument("runs", nargs="+")
    c = sub.add_parser("compare")
    c.add_argument("--reference", nargs="+", required=True), c.add_argument("--candidate", nargs="+", required=True)
    c.add_argument("--margin", type=float, required=True)
    for p in (f, c):
        p.add_argument("--id", default="id"), p.add_argument("--score", default="score")
    a = ap.parse_args()
    if a.cmd == "floor":
        if len(a.runs) < 2:
            sys.exit("the noise floor needs at least two repeat runs; three is the minimum that says anything")
        s = summarise(a.runs, a.id, a.score)
        same = all(i == s["items"][0] for i in s["items"])
        del s["items"]
        s.update(noise_floor=s["sd_of_run_means"], same_items_in_every_run=same,
                 note="rough estimate from few repeats" if s["runs"] < 5 else "")
        print(json.dumps(s, indent=1))
        return 0 if same else 1
    if a.margin < 0:
        sys.exit("--margin is how far below the reference a candidate may score; it cannot be negative")
    r, k = summarise(a.reference, a.id, a.score), summarise(a.candidate, a.id, a.score)
    same = all(i == r["items"][0] for i in r["items"] + k["items"])
    drop = r["mean"] - k["mean"]
    floor = r["sd_of_run_means"]
    more_failures = max(k["items_failed"]) > max(r["items_failed"])
    ok = same and not more_failures and drop <= a.margin
    out = {"reference_mean": r["mean"], "candidate_mean": k["mean"], "drop": drop, "margin": a.margin,
           "noise_floor": floor, "reference_runs": r["runs"], "candidate_runs": k["runs"],
           "reference_failed_items": r["items_failed"], "candidate_failed_items": k["items_failed"],
           "same_items": same, "result": "PASS" if ok else "FAIL", "notes": []}
    if floor is None:
        out["notes"].append("one reference run: noise floor unknown, so this result cannot be told apart from noise")
    else:
        if abs(drop) <= floor:
            out["notes"].append("difference is within the noise floor: do not report it as better or worse")
        if a.margin < floor:
            out["notes"].append("margin is smaller than the noise floor: this harness cannot enforce it; "
                                "add items or repeats, or widen the margin")
    if not same:
        out["notes"].append("runs do not cover the same items")
    if more_failures:
        out["notes"].append("candidate has more failed items than any reference run")
    print(json.dumps(out, indent=1))
    return 0 if ok else 1


sys.exit(main())
