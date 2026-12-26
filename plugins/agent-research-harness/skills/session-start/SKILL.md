---
name: session-start
description: Open a work session on a research project. Reads the goal and lab log, checks for stale sources and drift, and states the one thing this session will finish.
---
1. Read `GOAL.md`, the newest entry of `docs/LAB_LOG.md`, and the front page of the research record, `docs/research/README.md`. Do not rely on memory of earlier sessions.
2. Run `git status` and `git log -3 --oneline` if this is a repository. Report uncommitted work.
3. List rows in `docs/SOURCES.md` older than 30 days. Name the ones today's work depends on; those get rechecked first (`/agent-research-harness:freshness-check`).
4. If the project has a lockfile, check the environment matches it and report drift.
5. If a paid job ran last session, confirm nothing is still running and state spend so far against the cap.
6. State in two sentences what this session will finish and which line of `GOAL.md` it serves. If it serves none, stop and ask the owner.
7. Size the work to the time the owner has. Prefer one finished thing to two started ones.
