# {{PROJECT}}

Read `GOAL.md` and the newest entry of `docs/LAB_LOG.md` before doing anything. The harness design is in `docs/HARNESS.md`. What is known so far, and how each experiment was designed and what it found, is in `docs/research/`.

"The owner" below is the person named in `GOAL.md`.

## Evidence rules (no exceptions)
- A number may be stated only with its source: a run record (file and run id), a file and line, or a URL read in this session. Otherwise write "estimate" and give the reasoning.
- Never write a citation from memory. Fetch it by identifier, record it in `docs/SOURCES.md`, and say whether you read the abstract or the full text.
- A claim about what a paper, library, model or service does needs the passage or code it rests on. Write "as far as I can tell" when it is inferred.
- Failed or skipped items are reported as counts. Never drop them silently. No bare `except`.
- If a result goes against the expected story, report it first.
- State the trust level of every result: checked, calibrated or measured (see `docs/HARNESS.md`).

## Freshness rules
- Before using a library, model or service interface, or quoting a price or deadline, read the current source and log it in `docs/SOURCES.md` with the date. A row older than 30 days is stale: recheck before relying on it.
- When code changes, update the document that describes it in the same commit, or delete the stale text.

## Frozen files
Paths listed in `.claude/frozen.txt` cannot be changed (a hook blocks it). Changing one needs the owner's decision recorded in the lab log first, and the owner edits the list by hand. Do not work around the hook.

## Money and outside actions
- No paid job without a pilot record (`/agent-research-harness:pilot-run`) and the owner's spending cap in `GOAL.md`.
- Every paid job has a hard stop that does not depend on anyone watching: a time limit, a spend counter, or both.
- No account creation, message, submission, publication or contact with other people without the owner's explicit yes.

## The research record
`docs/research/` is kept current by the `research-scribe` agent (`/agent-research-harness:document-research`): after each experiment, when a design is decided, and at the end of a session. A planned experiment gets its page before it runs. Do not write results into the record by hand from the conversation; the scribe reads the run records.

## Speed and cost changes
A cheaper or faster setting is adopted only through `/agent-research-harness:optimize-safely`: measure first, change one thing, and keep it only if the harness's pass test holds on the fixed sample.

## Routines
`/agent-research-harness:session-start`, `session-end`, `design-harness`, `pilot-run`, `optimize-safely`, `document-research`, `freshness-check`, `verify-claims`. Agents: `research-scribe`, `results-verifier`, `claim-checker`.

## Secrets
Only in `.env` (mode 600, never committed) or the provider's secret store. Never in scripts, logs, chat or commits.
