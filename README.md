# agent-research-harness

A Claude Code plugin for research and evaluation work done with an agent. It sets up rules, routines and guards so that results are traceable, paid runs are piloted first, and speed-ups are kept only when they leave the results unchanged.

It came out of one real project: re-running a set of model evaluation experiments on a cloud GPU. The pilot routine cut that project's projected run from about 27 hours to about 5, with every output identical to the reference. `docs/PLAYBOOK.md` has the habits behind it.

## Install

```
/plugin marketplace add parastoofalakaflaki/agent-research-harness
/plugin install agent-research-harness@agent-research-harness
```

Then, in a new project folder:

```
/agent-research-harness:init
```

## What you get

**Project skeleton** (`init`): `CLAUDE.md` with evidence and freshness rules, `GOAL.md`, a lab log, a source log, and a frozen-file list.

**Routines**

| Skill | Use it |
|---|---|
| `init` | Once, to set up a project |
| `design-harness` | Before writing pipeline or experiment code |
| `pilot-run` | Before any paid or long job |
| `optimize-safely` | When a job is too slow or too expensive |
| `session-start`, `session-end` | Around each work session |
| `freshness-check` | Before relying on an interface, price or deadline |
| `verify-claims` | Before a document leaves the project |

**Reviewer agents**, both read-only: `results-verifier` recomputes numbers from raw records; `claim-checker` checks citations and facts against their sources.

**Guards** (hooks). They do nothing in a project without a frozen list or credentials in play.
- Files listed in `.claude/frozen.txt` cannot be changed by the agent.
- Text that looks like a credential cannot be written to a file or a command, and a commit with a staged `.env` is blocked.

**Scripts**, standard-library Python:
- `compare_outputs.py`: item-by-item equality of two runs.
- `noise_floor.py`: run-to-run spread of a score, and a pass test against a margin.
- `spend_guard.py`: a spend counter that halts at a cap, for services billed per use.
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

## What is tested and what is not

- The scripts have tests: `python3 -I plugins/agent-research-harness/tests/test_scripts.py`.
- The routines were used, in an earlier project-specific form, on one evaluation-only project. The exact track is proven there. The scored track and the no-labels guidance follow established evaluation practice and have not yet been run end to end.
- It has not been used on a project that trains models.
- The shell-command guard is a tripwire, not a sandbox. See the playbook.

## Licence

MIT.
