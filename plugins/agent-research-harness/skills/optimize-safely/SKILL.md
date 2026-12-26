---
name: optimize-safely
description: Make a job faster or cheaper without changing its results. Use whenever a run looks too slow or too expensive, and before adopting any speed or cost setting. Measures first, changes one thing at a time, and keeps a change only if results hold on the fixed sample.
---
The rule this routine enforces: an estimate of where the cost goes is a guess until it is measured, and a saving is not a saving if it changes the answer.

1. **Reference pass.** Run the fixed pilot sample with the official, documented settings. Keep the outputs and the cost per item. This is the reference; never overwrite it.
2. **Measure where the cost goes** before proposing anything. For compute, time each stage (loading, the model call, post-processing, writing). For a per-token service, split input tokens, output tokens, retries and repeated context. Write the breakdown down with its run id.
3. **Write your guess next to the measurement.** If they disagree, say so first. Work on the largest measured share, not the one you expected.
4. **List candidate savings**, each with the reason it should not change results. Prefer switches the library or service documents over edits to its internals. Typical candidates are listed in the meter files under `/agent-research-harness:pilot-run`.
5. **Try one at a time**, cumulatively, on the same sample. After each:
   - Exact track: `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/compare_outputs.py" REFERENCE CANDIDATE --key <id fields> --field <output field>`. Keep the change only if every item matches and none is missing.
   - Scored track: `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/noise_floor.py" compare ...` with the margin and repeats fixed in `docs/HARNESS.md`. Keep the change only if it passes.
   - Any new failure or skipped item means the change is rejected, whatever the score says.
6. **Record every step**, kept or rejected, in the pilot record: setting, cost per item, pass test result, run id.
7. **Say what the saving gives up.** A skipped output that this experiment does not use may be needed by a later one. Name it.
8. Stop when the next candidate's possible saving is smaller than the cost of testing it.

Never adopt a change because the outputs "look the same". Never change the fixed sample, the scoring code or the margin to make a change pass; those are frozen for this reason.
