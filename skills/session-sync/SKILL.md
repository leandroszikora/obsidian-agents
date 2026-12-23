---
name: session-sync
description: Loads and saves session context for an obsidian-agents vault. Start mode reads only NOW.md for a cold start; close mode overwrites the session handoff, refreshes the active work and active decision lists, keeps NOW.md within its 150-line budget, and re-runs the vault health checker to refresh 99-Meta/Health.md when available. Use when the user says "start a session", "load context", "cold start", "wrap up", "write the handoff", "end session", or "sync the vault".
---

# Session Sync

Keeps `NOW.md` in an obsidian-agents vault accurate at the two moments that matter: session start and session close. Uses plain file operations only; the Obsidian CLI is optional and never required.

## 1. Locate the vault

Try in order and stop at the first that works:

1. Read `vaultPath` from `.obsidian-agents.local.json` in the repository root. It is valid only if `<vaultPath>/NOW.md` and `<vaultPath>/99-Meta/` exist.
2. Otherwise, use the current folder if it contains both `NOW.md` and `99-Meta/`.
3. Otherwise, ask the user for the vault path. Never guess a path or search the disk for one, and never create a vault.

Call the result `<vault>`. Choose the mode from the user's request: start words mean start mode, wrap-up words mean close mode.

## 2. Start mode

1. Read `<vault>/NOW.md` and nothing else.
2. Count its lines. If it has more than 150, tell the user it is over budget and name the sections to shorten; do not fix it unless asked, since close mode does that.
3. Summarize in a few lines: purpose, current milestone, active work, active decisions, and the last handoff's next step and blockers.
4. Lazy-load: open a note from `01-Work/`, `02-Knowledge/` or `03-Decisions/` only when the task needs it. Read `<vault>/AGENTS.md` and `<vault>/99-Meta/Vault Conventions.md` only just before creating or editing a note.

## 3. Close mode

Read `<vault>/99-Meta/Vault Conventions.md` first, and `<vault>/99-Meta/obsidian-agents.json` if it exists, then edit `<vault>/NOW.md` in place. Change exactly four things and leave every other byte alone, including the Project Snapshot:

1. **Handoff**: overwrite the body of `## Last Session Handoff`, keeping its heading and blockquote line. Use the layout in [handoff-format.md](./handoff-format.md). Replace the previous handoff; never append history.
2. **Active Work**: rebuild `## Active Work` from the notes in `01-Work/` whose frontmatter `status` is `in-progress` or `blocked`. For a change folder, read `proposal.md`. One line each: a `[[wikilink]]`, the status, and one short phrase. If none, write `- *(No active work items yet)*`.
3. **Active decisions**: rebuild `## Active Non-Negotiable Decisions` from the notes in `03-Decisions/` whose `status` is `active`, same line format. Superseded decisions never appear. If none, write `- *(No active decisions recorded yet)*`.
4. **Date**: set the vault's date property to today's date in `YYYY-MM-DD`. Its name is `updated_key` in `99-Meta/obsidian-agents.json`, else `project_fields.updated` there, else `updated` (the same order the `maintain-vault` checker uses). A Spanish vault, for example, may name it `actualizado`. Replace that property's value in place; never add a second date property beside it, such as an English `updated` next to `actualizado`. If the file is missing, unreadable or names no date key, use `updated`.

Then enforce the budget:

- Count the lines of `NOW.md`. If it exceeds 150, shorten list lines to a link plus one short line, then trim the handoff, until it fits. If it still does not fit, list the most recently updated items and tell the user the rest are omitted.
- Never write to `00-Inbox/`, and never create other notes just to record the handoff.

Then refresh the Health note when the `maintain-vault` checker is available:

```bash
python3 skills/maintain-vault/scripts/vault_health.py "<vault>" --json --note
```

Use the script path relative to this skill's sibling `maintain-vault/` folder if the working directory is elsewhere. If the checker is not present in the environment, skip this step and note that it was skipped. If it refuses to overwrite `99-Meta/Health.md` because the file lacks its generator marker, report that to the user instead of overwriting it.

Finish by reporting what the handoff says, the final `NOW.md` line count, and the health score (if the checker ran).

## Rules

- Read only frontmatter of work and decision notes when refreshing lists; do not read their bodies.
- Keep wikilinks in prose form (`[[Note]]`), not backtick paths.
- Do not rely on `.base` files; they are for human dashboards.
