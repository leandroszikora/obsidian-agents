---
name: project-status
description: Answers scoped status questions about an obsidian-agents project by reading note frontmatter only, never note bodies. Covers what is blocked, what is in progress, what is due soon, what changed since a date, and which decisions apply to an area. Use when the user asks "what's blocked", "what's in progress", "what is due this week", "what changed since Monday", "which decisions affect <area>", or "give me the status of <area>". Hands off to the status-reporter subagent when the answer needs note bodies.
---

# Project Status

Answers narrow status questions from structured metadata alone. Uses plain file operations; `.base` files and the Obsidian CLI are never required.

## 1. Locate the vault

Try in order and stop at the first that works:

1. Read `vaultPath` from `.obsidian-agents.local.json` in the repository root. It is valid only if `<vault>/NOW.md` and `<vault>/99-Meta/` exist.
2. Otherwise, use the current folder if it contains both `NOW.md` and `99-Meta/`.
3. Otherwise, ask the user for the vault path. Never guess a path or search the disk for one.

Call the result `<vault>`.

## 2. Pick the question

Read only the YAML frontmatter block (the lines between the first two `---`) of each candidate note. For a change folder in `01-Work/`, read `proposal.md` only. Skip `99-Meta/` and `00-Inbox/` unless asked.

| Question | Scope | Match |
|---|---|---|
| Blocked | `01-Work/` | `status: blocked` |
| In progress | `01-Work/` | `status: in-progress` |
| Due soon | `01-Work/` | `due` within the window (default 14 days from today), `status` not `done` or `discarded`; list overdue items first |
| Changed since `<date>` | all numbered folders | `updated` on or after the date, newest first |
| Decisions about `<area>` | `03-Decisions/` | `status: active` and `area` equals the area; also include `related` links that point into the area's work |
| Area status | `01-Work/` | `area` equals the area, grouped by `status` |

Resolve relative dates ("this week", "since Monday") to an absolute `YYYY-MM-DD` using today's date, and state the resolved date in the answer.

## 3. Answer

Reply with a short brief: a one-line headline with the count, then one line per note as `- [[Note Title]] — status, due or updated date, priority if set`. Keep it under 15 lines; if more notes match, show the first ones by priority, then date, and give the remaining count.

- Link notes with `[[wikilinks]]`, never backtick paths.
- Say what you could not tell from frontmatter, such as why an item is blocked.

## 4. Hand off to `status-reporter`

Use the `status-reporter` subagent instead of answering yourself when the question needs prose: why something is blocked, what a decision says, a narrative summary of an area, or anything that requires reading a note body. Agents without subagent discovery follow [status-reporter](../../agents/status-reporter.md) as written. Pass it the question, `<vault>`, and the matching notes you already found.

## Rules

- Never read note bodies here; that is the subagent's job.
- Never write to the vault. This skill is read-only.
- Treat a missing or malformed frontmatter field as unknown, not as a match, and mention the note under "could not classify" with its link.
- Controlled `status` and field meanings come from `<vault>/99-Meta/Vault Conventions.md`; read it only if a field looks unfamiliar.
