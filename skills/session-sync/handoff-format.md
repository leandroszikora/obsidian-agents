# Handoff format

The `## Last Session Handoff` section of `NOW.md` holds one handoff. Close mode replaces it wholesale each session.

## Layout

```markdown
## Last Session Handoff

> Overwrite this section at the end of each session (do not append endlessly).

- **Date**: YYYY-MM-DD
- **Agent**: Antigravity | Claude | Codex | Human
- **What changed**:
  - <one line per change, linking notes with [[wikilinks]]>
- **Next step**:
  - <the single most useful thing the next session should do>
- **Blockers / Open questions**:
  - None
```

## Rules

- Keep the heading and the blockquote line exactly as shown; replace everything below them up to the next `##` heading or end of file.
- Date is the session's date, in full ISO form.
- Agent is the runtime that wrote the handoff.
- At most 5 bullets under What changed, one line each. Summarize; do not paste diffs or logs.
- Next step is concrete and actionable by an agent with no memory of this session.
- Write `None` under Blockers when there are none.

## Example

```markdown
## Last Session Handoff

> Overwrite this section at the end of each session (do not append endlessly).

- **Date**: 2026-12-21
- **Agent**: Claude
- **What changed**:
  - Drafted [[01 Define export format]] and moved it to in-progress.
  - Recorded [[2026-12-21 Use plain Markdown exports]] as an active decision.
- **Next step**:
  - Implement the export command described in [[01 Define export format]].
- **Blockers / Open questions**:
  - Should exports include attachments? Waiting on the user.
```
