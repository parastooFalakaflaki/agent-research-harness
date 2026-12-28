---
name: research-harness
description: A complete way of running research, evaluation and model-pipeline projects with an AI agent so results can be trusted. Use when starting or resuming any research or analysis project, designing how results will be measured, before any paid or long run (cloud GPU, model API), when making a job faster or cheaper without changing its results, when checking numbers and citations, and when documenting experiments so the work can be picked up and audited.
argument-hint: "[routine] [details]"
---
This skill is the whole harness in one folder. It has nine routines, three reviewer roles, checking scripts and project templates. Read only the file the moment calls for.

`SKILL_DIR` in every file of this skill means this folder: `${CLAUDE_SKILL_DIR}`

## Which routine
If the owner named a routine, read its file and follow it. Otherwise pick by the moment:

| Moment | Read and follow |
|---|---|
| New project, nothing set up | `routines/init.md` |
| Start of a work session | `routines/session-start.md` |
| Before any experiment or pipeline code exists | `routines/design-harness.md` |
| Before any paid or long run, or after settings, hardware, provider or model change | `routines/pilot-run.md` |
| A run is too slow or too expensive | `routines/optimize-safely.md` |
| About to rely on a library, interface, price or deadline | `routines/freshness-check.md` |
| A number, table or citation is about to be shown to someone | `routines/verify-claims.md` |
| An experiment finished, a design was decided, or the approach changed | `routines/document-research.md` |
| End of a work session | `routines/session-end.md` |

Where a routine names another routine, read that routine's file under `routines/`.

## The rules that always hold
A set-up project has them in its own `CLAUDE.md`. In a project that is not set up yet, read `templates/CLAUDE.md` and work by it. In short:
- A number is stated only with its source: a run record, a file and line, or a page read in this session. Otherwise it is called an estimate.
- No citation from memory. No price, deadline or interface from memory.
- Failed and skipped items are reported as counts. A result against the expected story is reported first.
- Files listed in `.claude/frozen.txt` are not edited without the owner's recorded decision.
- No paid run without a pilot record, a spending cap and the owner's yes.
- Secrets live only in `.env` or the provider's secret store.

## Reviewer roles
Routines hand work to `research-scribe`, `results-verifier` and `claim-checker`. Their instructions are in `roles/`. If the session has an agent of that name, use it. If not, start a fresh subagent, give it the role file as its instructions with `SKILL_DIR` replaced by the real path, and give it only the inputs the routine lists. Never give a reviewer the conversation or the answer you expect: its value is that it has not seen your argument. The two read-only roles must not edit anything; say so when you start them.

## Guards
The frozen-file guard and the secret scan only work as hooks. A skill cannot switch hooks on by itself, so `routines/init.md` installs them into the project's `.claude/settings.json`, with the owner's yes. Until its self-test passes, do not describe any file as frozen or any secret as guarded.

## Depth
`reference/` holds the harness tracks (exact, scored, no labels). `meters/` holds one file per way a provider bills. `PLAYBOOK.md` explains the habits behind all of it and what the harness cannot do.
