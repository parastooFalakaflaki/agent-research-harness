# Scored track

For outputs that vary between runs: anything produced by a language model, sampling, or a service that changes underneath you.

**Pass test.** A changed setting is acceptable only if its score on the frozen evaluation set is no more than the agreed margin below the reference, no rule check newly fails, and no item newly fails or is skipped.

## Write down before the first run
1. **The score.** One number per item, from code where possible. Prefer a binary or small fixed scale to free-form quality.
2. **The margin.** How much lower a cheaper setting may score and still be kept. This is the owner's decision about what quality is worth; it is not a statistical output.
3. **The number of repeats** used to measure noise (five is a reasonable default; three is the minimum that says anything).

## Measure the noise floor
Run the unchanged reference pipeline on the same set several times. The spread of the overall score across those runs is the noise floor. `scripts/noise_floor.py floor` reports it.

- A difference smaller than the noise floor is not a difference. Do not report it as an improvement or a regression.
- If the margin is smaller than the noise floor, the harness cannot enforce the margin. Enlarge the evaluation set, add repeats, or accept a wider margin, and say which.
- A few repeats give a rough estimate. Report the number of repeats next to the figure.

## If a model does the grading
Guidance read on the page cited in `docs/SOURCES.md` of the harness's repository: use detailed rubrics, ask for a specific constrained verdict rather than a qualitative one, and let the grader reason before it gives the verdict. It also says to test an LLM grader for reliability before scaling it.

- The grader is checked against labels the owner made, on a sample the grader has not been tuned on. Report agreement as counts (for example 44 of 50).
- State the acceptable agreement before measuring it.
- Use a different model or configuration for grading than for producing, where possible. A model grading its own output shares its blind spots.
- Measure the grader's own run-to-run agreement. An unstable grader adds to the noise floor.
- Freeze the rubric and the grader prompt. A changed rubric is a new harness, and earlier scores are not comparable with later ones.

## Comparing a candidate with the reference
`scripts/noise_floor.py compare` takes the repeat runs of the reference and one or more runs of the candidate, and reports the difference, the noise floor, the margin, and pass or fail. It also counts items present in one and missing from the other.
