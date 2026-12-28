# agent-research-harness

A Claude Code plugin for research and evaluation work done with an agent. It sets up rules, routines and guards so that results are traceable, paid runs are piloted first, and speed-ups are kept only when they leave the results unchanged.

It came out of one real project: re-running a set of model evaluation experiments on a cloud GPU. The pilot routine cut that project's projected run from about 27 hours to about 5, with every output identical to the reference. `docs/PLAYBOOK.md` has the habits behind it.

## Install

```
/plugin marketplace add parastooFalakaflaki/agent-research-harness
/plugin install agent-research-harness@agent-research-harness
```

## How to use

Routines are typed as `/agent-research-harness:<name>`. You can also just describe what you want ("pilot this before we run it") and Claude will pick the routine. Setup is the exception: `init` only runs when you type it.

**1. Set up the project, once.**

```
/agent-research-harness:init
```

It creates `CLAUDE.md`, `GOAL.md`, `docs/LAB_LOG.md`, `docs/SOURCES.md`, `docs/HARNESS.md` and `.claude/frozen.txt`, and never overwrites a file that exists. Fill in `GOAL.md` with Claude: the question, what done looks like, and what would count against the expected answer. Write a spending cap there before any paid run.

**2. Design the harness before writing the experiment.**

```
/agent-research-harness:design-harness
```

You decide what "correct" means for each output, fix the evaluation set and a small pilot sample, and choose a track (exact or scored). The result is `docs/HARNESS.md`, ending in a one-sentence pass test.

**3. Freeze what gives results their meaning.** Add the scoring code, evaluation set and pilot sample to the frozen list yourself, in a terminal. Claude cannot edit this list, on purpose.

```
echo "src/metrics.py" >> .claude/frozen.txt
```

**4. Build, then pilot before any paid or long run.**

```
/agent-research-harness:pilot-run
```

It checks today's prices, runs two or three items as a smoke test, then the fixed sample with official settings. You get cost per item, failures as a count, and a projection of the full run against your cap. It then stops and asks. Nothing large runs without your yes.

**5. If the projection is too high, optimise without changing results.**

```
/agent-research-harness:optimize-safely
```

It measures where the cost goes, tries one saving at a time, and keeps a saving only if the pass test holds on the same sample.

**6. Keep the research record current.**

```
/agent-research-harness:document-research
```

Run it when an experiment's design is decided, after each run, and after a decision that changes the approach. The record lives in `docs/research/`: a front page (state now, how to pick this up, how the solution works, a table of experiments) and one page per experiment (question, design, runs, what went against expectation, results with their source files, limits, how to reproduce). An audit script then checks that every page is complete, every cited path exists and no run folder is left undocumented.

**7. Before a number or a document leaves the project.**

```
/agent-research-harness:verify-claims report.md runs/
```

Two read-only agents recompute the numbers from the raw records and check each citation and fact against its source.

**Every session.** Start with `/agent-research-harness:session-start` and end with `/agent-research-harness:session-end`. The first reads the goal and the last log entry and names the one thing to finish. The second runs the tests, writes the log entry and commits.

**When relying on something outside the project** (a library interface, a price, a deadline): `/agent-research-harness:freshness-check`.

### What stays yours

The question, the spending cap, the frozen list, the margin on the scored track, any labels, and anything that reaches other people. See `docs/PLAYBOOK.md`.

### Using the scripts directly

They are plain Python with no dependencies, under `plugins/agent-research-harness/scripts/`:

```
python3 compare_outputs.py reference.jsonl candidate.jsonl --key id --field output
python3 noise_floor.py floor run1.jsonl run2.jsonl run3.jsonl
python3 noise_floor.py compare --reference run1.jsonl run2.jsonl run3.jsonl --candidate new.jsonl --margin 0.02
python3 spend_guard.py total runs/spend.jsonl --cap 5
```

Each exits with a non-zero code when the test fails, so it can gate a script.

## What you get

**Project skeleton** (`init`): `CLAUDE.md` with evidence and freshness rules, `GOAL.md`, a lab log, a source log, and a frozen-file list.

**Routines**

| Skill | Use it |
|---|---|
| `init` | Once, to set up a project |
| `design-harness` | Before writing pipeline or experiment code |
| `pilot-run` | Before any paid or long job |
| `optimize-safely` | When a job is too slow or too expensive |
| `document-research` | After each experiment or decision, to keep the research record current |
| `session-start`, `session-end` | Around each work session |
| `freshness-check` | Before relying on an interface, price or deadline |
| `verify-claims` | Before a document leaves the project |

**Agents.** `research-scribe` keeps the research record: a front page and one page per experiment, written from the run records, so the project can be picked up cold and audited. It writes only under `docs/research/`. Two reviewers are read-only: `results-verifier` recomputes numbers from raw records, and `claim-checker` checks citations and facts against their sources.

**Guards** (hooks). They do nothing in a project without a frozen list or credentials in play.
- Files listed in `.claude/frozen.txt` cannot be changed by the agent.
- Text that looks like a credential cannot be written to a file or a command, and a commit with a staged `.env` is blocked.

**Scripts**, standard-library Python:
- `compare_outputs.py`: item-by-item equality of two runs.
- `noise_floor.py`: run-to-run spread of a score, and a pass test against a margin.
- `spend_guard.py`: a spend counter that halts at a cap, for services billed per use.
- `check_research_record.py`: audits the research record's structure: required sections, cited paths that exist, every run folder covered by a page.
- `check_arxiv_ids.py`: confirms cited arXiv identifiers exist and prints their titles.

## Two tracks

**Exact track**, for deterministic work. A changed setting passes only if every output on the fixed sample is identical to the reference.

**Scored track**, for model pipelines and anything that varies between runs. A changed setting passes only if its score stays within a margin written down in advance, judged against the measured run-to-run noise. With few or no human labels, results carry a trust level (checked, calibrated or measured) so they are not over-read.

## Cost meters

The pilot is the same for any metered resource; a small meter file says what the unit is and how the hard stop works.

| Meter | Status |
|---|---|
| Compute billed by time | Used on one real project (Modal, December 2026) |
| Model API billed by tokens | Written and unit-tested; not yet run against a live service |

No prices are stored. The pilot reads them on the day.

## As one skill, without the plugin

The same harness also ships as a single self-contained skill, `research-harness`, in [skill/research-harness](skill/research-harness). Use it where plugins are not available, or when you want one thing to call.

Install it for every project on your machine:

```bash
git clone https://github.com/parastooFalakaflaki/agent-research-harness.git && mkdir -p ~/.claude/skills && cp -R agent-research-harness/skill/research-harness ~/.claude/skills/
```

Then type `/research-harness` and say what you are doing ("set up this project", "pilot this run", "document the experiments"). It picks the routine.

What differs from the plugin:

- **One entry point.** The nine routines are files inside the skill, read when needed.
- **Guards are installed per project.** A skill cannot switch hooks on by itself, so its set-up routine asks first, then adds the frozen-file guard and the secret scan to the project's `.claude/settings.json`.
- **Reviewers are role files.** The scribe, results verifier and claim checker are started as fresh subagents from `roles/`. Their tool limits are instructions, not enforced as they are in the plugin.

Use one or the other in a project, not both. The skill is generated from the plugin by `tools/build_skill.py`, and a test fails if the two drift apart.

## What is tested and what is not

- The scripts have tests: `python3 -I plugins/agent-research-harness/tests/test_scripts.py`.
- The routines were used, in an earlier project-specific form, on one evaluation-only project. The exact track is proven there. The scored track and the no-labels guidance follow established evaluation practice and have not yet been run end to end.
- The standalone skill's scripts were run end to end in an empty folder (project set-up, guard install, record audit), and the installed guard blocks an edit to a frozen file in a test. The skill has not yet been invoked in a live session, so routine selection and the guards' self-test in a new session are unproven.
- The research scribe was tested on one real project with two days of undocumented work. It wrote eight experiment pages covering all 14 run records, and found 11 places where the project's own documents disagreed with its records. A fresh agent given only those pages could re-verify every finished number and name the next step; what it could not do went back into the scribe's instructions. That was done by running the agent's instructions directly, not through an installed copy of the plugin.
- It has not been used on a project that trains models.
- The shell-command guard is a tripwire, not a sandbox. See the playbook.

## Licence

MIT.
