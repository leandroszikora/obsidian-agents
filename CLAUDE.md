# CLAUDE.md

@AGENTS.md

## Claude-Specific Notes

- All shared rules, repository structure, and multi-agent conventions live in `AGENTS.md`. Do not duplicate them here.
- This setup targets **Claude Code**. Claude.ai and Claude Desktop do not read `CLAUDE.md`; skills must be uploaded there manually.
- Project skills are discovered through `.claude/skills` and subagents through `.claude/agents` (both symlinked to the shared `skills/` and `agents/` folders).
- The local vault lives outside this repository. Locate it through `.obsidian-agents.local.json` as described in "Repo ↔ Vault Binding" in `AGENTS.md`; Claude Code will ask for permission the first time it reads or writes there.
