#!/usr/bin/env python3
"""A spend counter with a hard stop, for services that bill per use and will not stop for you.

Copy this file into the project and import it, or use the command line. It never talks to a provider and
holds no prices: the caller passes the prices it read today (see the freshness rule).

    guard = SpendGuard("runs/spend.jsonl", cap_usd=5.00)
    guard.check()                                   # raises CapReached before a call, if the cap is reached
    usage = call_the_service(...)
    guard.add(input_tokens=usage_in, output_tokens=usage_out,
              usd_per_million_input=PRICE_IN, usd_per_million_output=PRICE_OUT, note="item 17")

Take token counts from the service's own usage report, not from an estimate. The ledger is append-only, one
JSON line per charge, so the total survives a crash and a resumed run keeps counting from where it was.

    python3 -I spend_guard.py total runs/spend.jsonl [--cap 5]      exit 1 if the cap is reached
"""
import json, os, sys, time


class CapReached(RuntimeError):
    pass


class SpendGuard:
    def __init__(self, ledger, cap_usd):
        if cap_usd <= 0:
            raise ValueError("cap_usd must be positive")
        self.ledger, self.cap = ledger, float(cap_usd)
        os.makedirs(os.path.dirname(os.path.abspath(ledger)), exist_ok=True)
        self.total = total(ledger)

    def check(self):
        if self.total >= self.cap:
            raise CapReached(f"spent ${self.total:.4f} of ${self.cap:.2f} cap; no further calls")

    def add(self, usd=None, input_tokens=0, output_tokens=0, usd_per_million_input=None,
            usd_per_million_output=None, note=""):
        if usd is None:
            if usd_per_million_input is None or usd_per_million_output is None:
                raise ValueError("pass usd, or both prices with the token counts")
            usd = input_tokens / 1e6 * usd_per_million_input + output_tokens / 1e6 * usd_per_million_output
        if usd < 0:
            raise ValueError("a charge cannot be negative")
        row = {"t": time.time(), "usd": usd, "input_tokens": input_tokens, "output_tokens": output_tokens, "note": note}
        with open(self.ledger, "a") as fh:
            fh.write(json.dumps(row) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
        self.total += usd
        return self.total


def total(ledger):
    if not os.path.exists(ledger):
        return 0.0
    with open(ledger) as fh:
        return sum(json.loads(line)["usd"] for line in fh if line.strip())


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["total"]), ap.add_argument("ledger"), ap.add_argument("--cap", type=float)
    a = ap.parse_args()
    t = total(a.ledger)
    print(json.dumps({"spent_usd": round(t, 6), "cap_usd": a.cap, "reached": a.cap is not None and t >= a.cap}))
    sys.exit(1 if a.cap is not None and t >= a.cap else 0)
