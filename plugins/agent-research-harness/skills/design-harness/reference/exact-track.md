# Exact track

For work whose outputs are deterministic: numerical evaluation, inference with fixed weights and settings, data processing.

**Pass test.** A changed setting is acceptable only if every output on the fixed pilot sample is identical to the reference, and no item is missing or newly failed.

- Decide what "identical" means before the first comparison: bit-for-bit, or equal within a stated numerical tolerance. If a tolerance is used, write the number and the reason (for example a different device or precision). A tolerance chosen after seeing the differences is not a tolerance.
- Store the full outputs in the run records, not only the scores. Two runs can have the same score and different outputs.
- Compare with `scripts/compare_outputs.py`, which reports identical, different, and missing counts on each side.
- Confirm determinism once: run the reference settings twice and compare. If the two runs differ, this output belongs on the scored track.
- Reproduce a known result before producing a new one. If earlier numbers exist (a previous run, a published table), rerun that exact configuration first and explain every difference.
