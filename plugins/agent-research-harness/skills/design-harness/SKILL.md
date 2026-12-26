---
name: design-harness
description: Design the evaluation harness for a research project or a model pipeline before any pipeline code is written. Use when starting experiments, when building a pipeline whose outputs cannot be compared for equality, and when there are few or no human labels. Produces docs/HARNESS.md and the list of files to freeze.
---
The harness decides what every later result means. Design it before the thing it measures, and write each choice down before any result exists, so the choice cannot be bent to fit.

Work through these with the owner. Write the answers into `docs/HARNESS.md`.

## 1. Stakes
Ask what a wrong output costs and who acts on it. A one-off analysis needs less harness than a pipeline people will rely on. Say which parts below you are scaling down, and why.

## 2. Outputs and how each is checked
List every output. Put each in the cheapest row that fits:

| Kind | Check |
|---|---|
| Deterministic computation | Exact comparison with a reference |
| Has rules (format, required fields, totals, quotes that must appear in the source) | Code, on every item |
| A fact or label | Against an agreed answer |
| A judgment (summary, analysis, recommendation) | A written rubric, scored by a grader that has itself been checked |

Push as much as possible into the first two rows. Judgment checks are the most expensive and the least reliable.

## 3. Choose the track
- **Exact track**: outputs are deterministic. The pass test is "identical on every item". Read `reference/exact-track.md`.
- **Scored track**: outputs vary between runs. The pass test is "score within the agreed margin, beyond the noise floor". Read `reference/scored-track.md`.
- If there are few or no human labels, also read `reference/no-labels.md` and state the trust level.

A project can use both tracks for different outputs.

## 4. The fixed evaluation set
Where it comes from, how many items, and which awkward cases are included on purpose. Record its hash. It never changes silently; a new version gets a new name.

## 5. The fixed pilot sample
A small subset of the evaluation set, chosen by a stated rule (for example evenly spaced), used for every pilot and optimisation step so they are comparable.

## 6. Scoring code
Tested before it is trusted: against an independent implementation, or against cases worked by hand. State which.

## 7. Records
Every run stores: inputs or their ids, raw outputs, settings, code version, model or library version, cost per item, and a separate list of failed items with the reason. Runs are resumable and never overwrite earlier records.

## 8. What would count against the expected answer
Copy it from `GOAL.md`, and say which measurement would show it.

## 9. Freeze
List the files to freeze: scoring code, evaluation set, pilot sample, and on the scored track the rubric, the grader prompt and the margin. The owner adds them to `.claude/frozen.txt` by hand. Record the decision in `docs/LAB_LOG.md`.

Then run `/agent-research-harness:document-research` so each planned experiment has a page, with its design and today's date, before any result exists.

Finish by stating the pass test in one sentence. `/agent-research-harness:pilot-run` and `/agent-research-harness:optimize-safely` will use exactly that sentence.
