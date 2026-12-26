# Few or no human labels

Without labels you can catch many errors and detect that a change made things different. You cannot know how accurate the pipeline is. The harness must say which of these it is giving.

## Checks that need no labels
- **Rules.** Format, required fields, totals, possible dates, quotes that must appear verbatim in the source.
- **Consistency.** The same input twice, reworded, or with irrelevant details changed. An answer that flips is wrong at least once.
- **Support.** Every claim in an output is traced to a passage in the input. An unsupported claim is flagged.
- **Constructed cases.** Inputs where the answer is known because you made it so: plant a known fact, or alter a real input in a controlled way.
- **Independent methods.** A second model or a simple baseline. Disagreement shows where to look.

## What these cannot show
- A grader's score is an opinion until the grader has been checked against something real.
- Agreement between two methods shows consistency, not correctness. Both can be wrong the same way.

## Getting from no labels to a few
1. Run the label-free checks on everything.
2. Pick the 30 to 50 most informative items: failed checks, disagreements, and a random handful as a control.
3. The owner labels those.
4. Use them to check the grader and to give a rough accuracy figure. State the count and say the margin is wide.

Because the items were picked for being difficult, accuracy on them understates accuracy overall. Report the random handful separately.

## Trust levels
State one on every result.

| Level | What exists | What may be claimed |
|---|---|---|
| Checked | Rules, consistency, support | "No detected errors of these kinds" |
| Calibrated | The above and a small labelled sample | "Roughly X correct of N labelled, wide margin" |
| Measured | A labelled set large enough for the claim | "X% correct" |

If no one can say what the right answer is, the output is a set of hypotheses. The harness still controls cost and catches regressions, and it prints no accuracy figure.

**Pass test at the "checked" level.** A changed setting is acceptable if no rule check newly fails, consistency is no worse, and agreement with the reference setting is at least the agreement between two runs of the reference itself. This guards against regressions. It does not show the reference was right.
