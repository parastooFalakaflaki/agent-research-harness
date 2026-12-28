# init

When: once, at the start of any research, evaluation or analysis project. Only when the owner asks for it.

1. Ask the owner two things if they are not already clear: the project's name, and the name to record as owner. Do not guess either.
2. Run `python3 -I "SKILL_DIR/scripts/init_project.py" "SKILL_DIR/templates" . --project "<name>" --owner "<owner>"` from the project root. It never overwrites a file. Report both counts it prints.
3. If a `CLAUDE.md` already existed, show the owner the template's rules and ask whether to merge them in. Do not merge without a yes.
4. If the folder is not a git repository, ask before running `git init`.
5. Install the guards. Tell the owner what this changes: two scripts are copied to `.claude/hooks/`, and four hook entries are added to `.claude/settings.json`; nothing already there is removed. On their yes, run `python3 -I "SKILL_DIR/scripts/install_guards.py" .` and report the line it prints. Hooks are read when a session starts, so the next step needs a new session.
6. Fill in `GOAL.md` with the owner: the question, what done looks like, what would count against the expected answer, and what is out of scope. Leave the spending cap as "Not set" unless the owner gives an amount and a period.
7. In a new session, check the guards are live, and say plainly if the check fails. Ask the owner to run `echo harness-selftest.txt >> .claude/frozen.txt` in a terminal, then try to create `harness-selftest.txt` with the Write tool. It must be blocked. Then ask the owner to delete that line from the list. If the write is not blocked, the hooks are not active: tell the owner, and do not describe any file as frozen until it is fixed.
8. Tell the owner the research record starts empty at `docs/research/README.md` and is filled by the `document-research` routine.
9. Say what comes next: the `design-harness` routine, before any pipeline or experiment code.
