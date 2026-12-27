# Handoff format

The `## Last Session Handoff` section of `NOW.md` holds one handoff. Close mode replaces it wholesale each session. A vault in another language keeps its own heading, blockquote line and field labels (for example `## Último traspaso de sesión`, `**Fecha**`, `**Próximo paso**`); the layout below shows the standard ones.

## Layout

```markdown
## Last Session Handoff

> Overwrite this section at the end of each session (do not append endlessly).

- **Date**: YYYY-MM-DD
- **Agent**: Antigravity | Claude Code | Codex | Human
- **What changed**:
  - <one line per change, linking notes with [[wikilinks]]>
- **Next step**:
  - <the single most useful thing the next session should do>
- **Blockers / Open questions**:
  - None
```

## Rules

- Keep the heading and the blockquote line exactly as the vault has them; replace everything below them up to the next `##` heading or end of file.
- Date is the session's date, in full ISO form.
- Agent is the runtime that wrote the handoff, spelled exactly as in the layout (`Claude Code`, not `Claude`).
- At most 5 bullets under What changed, one line each. Summarize; do not paste diffs or logs.
- Next step is concrete and actionable by an agent with no memory of this session.
- Under Blockers / Open questions, carry forward every question the previous handoff left open unless this session answered it; say so in What changed when you answered one. Write `None` only when nothing is open.
- Link notes with plain `[[wikilinks]]`. A wikilink inside backticks shows as code in Obsidian.

## Example

```markdown
## Last Session Handoff

> Overwrite this section at the end of each session (do not append endlessly).

- **Date**: 2026-12-21
- **Agent**: Claude Code
- **What changed**:
  - Drafted [[01 Define export format]] and moved it to in-progress.
  - Recorded [[2026-12-21 Use plain Markdown exports]] as an active decision.
- **Next step**:
  - Implement the export command described in [[01 Define export format]].
- **Blockers / Open questions**:
  - Should exports include attachments? Waiting on the user.
```
