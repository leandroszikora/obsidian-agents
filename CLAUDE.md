# CLAUDE.md

@AGENTS.md

## Claude-Specific Notes

- All shared rules, repository structure, and multi-agent conventions live in `AGENTS.md`. Do not duplicate them here.
- This setup targets **Claude Code**. Claude.ai and Claude Desktop do not read `CLAUDE.md`; skills must be uploaded there manually.
- Project skills are discovered through `.claude/skills` and subagents through `.claude/agents` (both symlinked to the shared `skills/` and `agents/` folders).
- Machine-local context (e.g. the local vault path) lives in the gitignored `AGENTS.local.md`. If it exists, it is imported below:

@AGENTS.local.md
