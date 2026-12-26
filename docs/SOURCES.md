# Sources

What this plugin's files rest on. A row older than 30 days is stale: recheck before relying on it.

| Date checked | Fact relied on | Source | Read |
|---|---|---|---|
| 2026-12-26 | Plugin layout, `.claude-plugin/plugin.json` fields, `hooks/hooks.json` wrapper shape, `${CLAUDE_PLUGIN_ROOT}` substitution in hook commands and skill bodies | https://code.claude.com/docs/en/plugins-reference.md | page |
| 2026-12-26 | Marketplace file needs `name`, `owner`, `plugins`; each entry needs `name` and `source` relative to the marketplace root; install id is `plugin@marketplace` | https://code.claude.com/docs/en/plugin-marketplaces.md | page |
| 2026-12-26 | Skill frontmatter fields (`name`, `description`, `disable-model-invocation`, `argument-hint`); `${CLAUDE_SKILL_DIR}` substitution | https://code.claude.com/docs/en/skills.md | page |
| 2026-12-26 | Plugin subagents support `tools` and `disallowedTools`; `hooks`, `mcpServers`, `permissionMode` are ignored | https://code.claude.com/docs/en/sub-agents.md | page |
| 2026-12-26 | Model-graded evaluation: detailed rubrics, a specific constrained verdict, let the grader reason first; "Test to ensure reliability first, then scale" | https://platform.claude.com/docs/en/test-and-evaluate/develop-tests.md | page |
