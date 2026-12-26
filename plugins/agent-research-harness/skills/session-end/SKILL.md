---
name: session-end
description: Close a work session on a research project. Runs tests, checks claims, writes the lab log entry and commits.
---
1. Run the fast tests. Paste the command and its last lines; do not write "tests pass" without them.
2. If any number, table or citation was written this session, run `/agent-research-harness:verify-claims` on the changed files.
3. Check each document that describes code changed this session. Update it or delete the stale part.
4. If an experiment ran, a design was decided, or the approach changed, run `/agent-research-harness:document-research` so the research record is current.
5. Add an entry at the top of `docs/LAB_LOG.md`: done, found (with sources), decided (by whom), unverified, next. Keep it under 12 lines. Anything that went against expectation goes first.
6. Compare the session's output with the aim stated at session start. Say plainly what was not finished.
7. Commit with a message naming the result. Never commit `.env` or anything the secret scan flags.
8. If a paid job ran: report the spend this period against the cap, say whether the figure is the provider's bill or your own estimate, and confirm nothing is still running.
