---
name: document-research
description: Bring the research record up to date so the project can be picked up at any time and audited. Use after an experiment or run finishes, when an experiment's design is decided, after a decision that changes the approach, and before ending a session in which any of those happened.
argument-hint: "[what changed]"
---
The record lives in `docs/research/`: a front page, and one page per experiment. The lab log says what happened each session; the record says what is known and how it was established.

1. Hand the work to the `research-scribe` agent. Tell it what changed in one or two factual sentences and where the new records are. Do not tell it what the results mean or what you hope they show; it reads the records itself.
2. When it returns, run `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/check_research_record.py" .` yourself. It checks that the front page and every experiment page have the required sections, that every path a page cites exists, that every experiment is in the register, and that every run folder is covered by some page. Paste its summary. Do not call the record current while it fails.
3. If pages with results changed, hand them to the `results-verifier` agent with the run records. Fix any mismatch in the page, not in the record.
4. Now and then, and always before handing the project to someone else, run a cold-read test: give a fresh agent only `docs/research/` and ask it the state, the next step, how the solution works, and what not to trust. What it cannot answer is what the record is missing.
5. Report to the owner: pages created and updated, gaps ("not recorded") as a count, and any disagreement found between documents and records. A disagreement is reported first.

For a planned experiment, run this before the experiment, so the design is on the page with its date before any result exists.
