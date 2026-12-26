---
name: pilot-run
description: Run a small fixed sample before any paid or long job, to measure cost per item, project the full cost against the spending cap, and catch failures cheaply. Use before the first cloud GPU job, before a large batch of model API calls, and again whenever settings, hardware, provider or model change.
---
No full run starts without a pilot record and the owner's yes. The pilot is the same for any metered resource; only the unit changes.

1. **Preconditions.** `GOAL.md` has a spending cap. `docs/HARNESS.md` names the fixed pilot sample and the pass test. If either is missing, stop and say which.
2. **Pick the meter.** Read the file under `meters/` that matches how the provider bills: `gpu-per-second.md` or `per-token-api.md`. If neither fits, read `meters/README.md` and write a new one first.
3. **Check today's prices and limits** with `/agent-research-harness:freshness-check`. Log them in `docs/SOURCES.md`. Never use a price from memory.
4. **Set the hard stop** the meter file describes, before the first paid call. Also tell the owner to set a spend limit on the provider's side; that one is theirs to set.
5. **Smoke test.** Two or three items, end to end, to catch setup failures for pennies. Check the records are complete and failures are listed.
6. **Reference pass.** The fixed pilot sample with official settings. Record cost per item, time per item, failures as a count, and the peak of whatever can run out (memory, rate limit).
7. **Sanity check the outputs.** If earlier or published numbers exist, compare. A pilot that is cheap and wrong is not a pilot.
8. **Optimise only if the projection calls for it**, through `/agent-research-harness:optimize-safely`.
9. **Project the full run:** items × measured cost per item, plus fixed overheads (start-up, data transfer, storage). Show it against the cap and against what has been spent this period. Label it an estimate and say what it leaves out. State what has not been measured, for example a different card or model than the one piloted.
10. **Write the pilot record** to `runs/pilots/<name>.json`: date, code version, provider, hardware or model, settings, sample definition, items, failures, cost per item, price used and its source, projection, and each optimisation step with its pass-test result.
11. **Confirm nothing is still running** and report what the pilot itself cost, saying whether that is the provider's figure or your own estimate.
12. **Stop and ask.** Give the projection and the options. The full run needs the owner's explicit yes.

If the full run will exceed any single job's time limit, split it into resumable pieces before asking.
