---
name: project-status
description: Answers status questions about a project tracked in an obsidian-agents vault (including repos bound via .obsidian-agents.local.json), returning a short brief with note links and a Not covered line. Reads frontmatter for quick lists and hands off to the status-reporter subagent when the question needs note bodies, such as why work is blocked, what would unblock it, what a decision says, or a summary of an area. Use whenever the user asks about project status, blockers, progress, due dates, recent changes, or area decisions: "what's blocked", "why is work blocked", "what would unblock X", "what's in progress", "what is due this week", "what changed since Monday", "which decisions affect <area>", or "give me the status of <area>".
---

# Project Status

Answers status questions from structured frontmatter, and hands off to `status-reporter` when the question needs note bodies. Uses plain file operations; `.base` files and the Obsidian CLI are never required.

## 1. Locate the vault

Try in order and stop at the first that works:

1. Read `vaultPath` from `.obsidian-agents.local.json` in the repository root. It is valid only if `<vault>/NOW.md` and `<vault>/99-Meta/` exist.
2. Otherwise, use the current folder if it contains both `NOW.md` and `99-Meta/`.
3. Otherwise, ask the user for the vault path. Never guess a path or search the disk for one.

Call the result `<vault>`.

## 2. Resolve the vault's names

Read `<vault>/99-Meta/obsidian-agents.json` if it exists. A vault that keeps its notes in its own language names its folders, properties and status words there; resolve them before reading any note. The table in step 3 uses the standard names; in such a vault match the vault's names instead. Each falls back to the standard name when the file is missing, unreadable or lacks the key:

| Standard | The vault's word |
|---|---|
| `01-Work/` | `backlog_folder` (for example `01-Backlog/`) |
| `status`, `updated` | `status_key`, `updated_key` (else `project_fields.updated`), for example `estado`, `actualizado` |
| Work statuses (`in-progress`, `blocked`, `done`, `discarded`, ...) | every key of `status_map` whose value is that status (for example `en-progreso`, `bloqueado`) |
| Decision statuses `active`, `superseded` | `statuses.decision`, which lists the vault's words in that order (for example `vigente`, `superado`) |
| `03-Decisions/` | the folder `99-Meta/Vault Conventions.md` names for decisions, else the numbered folder that holds the vault's decision notes (for example `03-Decisiones/`) |
| `due`, `area`, `priority`, `related` | the names the vault's work item and decision templates use; the standard name when they have none |

Match status words case-insensitively. When `statuses.decision` does not have exactly two words, ask the user which word means active instead of guessing. In the answer, write each status as the note writes it.

## 3. Pick the question

Read only the YAML frontmatter block (the lines between the first two `---`) of each candidate note. For a change folder in the work folder, read `proposal.md` only. Skip `99-Meta/` and `00-Inbox/` unless asked.

| Question | Scope | Match |
|---|---|---|
| Blocked | `01-Work/` | `status: blocked` |
| In progress | `01-Work/` | `status: in-progress` |
| Due soon | `01-Work/` | `due` within the window (default 14 days from today), `status` not `done` or `discarded`; list overdue items first |
| Changed since `<date>` | all numbered folders | `updated` on or after the date, newest first |
| Decisions about `<area>` | `03-Decisions/` | `status: active` and `area` equals the area; also include `related` links that point into the area's work |
| Area status | `01-Work/` | `area` equals the area, grouped by `status` |

Resolve relative dates ("this week", "since Monday") to an absolute `YYYY-MM-DD` using today's date, and state the resolved date in the answer.

## 4. Answer

Reply with a short brief: a one-line headline with the count, then one line per note as `- [[Note Title]] — status, due or updated date, priority if set`. Keep it under 15 lines; if more notes match, show the first ones by priority, then date, and give the remaining count.

- Link notes with `[[wikilinks]]`, never backtick paths.
- Say what you could not tell from frontmatter, such as why an item is blocked.

## 5. Hand off to `status-reporter`

Use the `status-reporter` subagent instead of answering yourself when the question needs prose: why something is blocked, what a decision says, a narrative summary of an area, or anything that requires reading a note body. Agents without subagent discovery follow [status-reporter](../../agents/status-reporter.md) as written.

1. **Pass** it the question in the user's own words, any date you resolved, `<vault>`, and the matching notes you already found. Do not ask for extra sections or another layout; the subagent has its own format.
2. **Return** its brief as your answer, word for word: the headline, every bullet with its `[[wikilinks]]`, and the `Not covered:` line last. The user sees only your reply, so whatever you drop is lost to them. Do not shorten the brief, turn it into a table, or replace a link with a title or folder name. If you must add something, such as a note you could not classify, put it in one sentence before the brief.

If the user asked for another format, use it, but keep every link and the `Not covered:` line.

## Rules

- Never read note bodies here; that is the subagent's job.
- Never write to the vault. This skill is read-only.
- Treat a missing or malformed frontmatter field as unknown, not as a match, and mention the note under "could not classify" with its link.
- Controlled `status` and field meanings come from `<vault>/99-Meta/Vault Conventions.md`; read it only if a field looks unfamiliar.
