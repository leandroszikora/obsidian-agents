---
name: session-sync
description: Loads and saves session context for an obsidian-agents vault. Start mode reads NOW.md for a cold start and checks the code repository's history for changes since the handoff; close mode overwrites the session handoff, refreshes the active work and active decision lists, keeps NOW.md within its 150-line budget, and re-runs the vault health checker to refresh 99-Meta/Health.md when available. Use when the user says "start a session", "load context", "cold start", "wrap up", "write the handoff", "end session", or "sync the vault".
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

1. Read `<vault>/NOW.md`. The only other reads are the drift check in step 3 (`PROJECT.md`'s `repo` property and local repository path, and git history).
2. Count its lines. If it has more than 150, tell the user it is over budget and name the sections to shorten; do not fix it unless asked, since close mode does that.
3. Check for drift: what landed on the code repository's default branch after the day of the handoff. Read the handoff's `Date`, then take as `<repo>` the first of these that is a git repository on this machine:

   1. The repository whose `.obsidian-agents.local.json` led to the vault.
   2. The local path in `PROJECT.md`, under "Local Code Repository" or that heading in the vault's own language (for example "Repositorio local"). Expand a leading `~`.
   3. The repository holding the working folder, else the one holding the vault, but only if `PROJECT.md`'s `repo` names its `origin` remote (same `owner/name`) or the vault is a subfolder of it.

   Any other repository a vault sits in holds the history of its notes, not of the code, so never fall back to it. If nothing fits, skip this check; when `repo` names a repository, say that drift was not checked because no local copy of it was found.

   ```bash
   git -C "<repo>" log "<default branch>" --since="<handoff date> 23:59:59" --first-parent --oneline
   ```

   Find `<default branch>` with `git -C "<repo>" symbolic-ref --short refs/remotes/origin/HEAD`, falling back to `main`, then `master`; a checkout on a feature branch must not count its own commits. `--first-parent` lists merge commits and squash-merged pull requests alike. The log starts after the handoff's day because the handoff has a date but no time, so that day's commits cannot be told apart from its own session's.

   When `<repo>` also holds the vault and the list is not empty, drop the commits that wrote the handoff itself, since its pull request can merge days after the session. This names them, given the first and last line of the handoff section in `NOW.md`:

   ```bash
   git -C "<vault>" blame -s --first-parent -L <first line>,<last line> -- NOW.md
   ```

   If any commit is left, tell the user: "N changes landed since the handoff of <date>; it may be stale", with up to five subjects. Never edit `NOW.md` in start mode. Run only git commands that read (the ones here, `rev-parse --show-toplevel` and `remote get-url origin`), and never fetch.
4. Summarize in a few lines: purpose, current milestone, active work, active decisions, and the last handoff's next step and blockers.
5. Lazy-load: open a note from `01-Work/`, `02-Knowledge/` or `03-Decisions/` only when the task needs it. Read `<vault>/AGENTS.md` and `<vault>/99-Meta/Vault Conventions.md` only just before creating or editing a note.

## 3. Close mode

Read `<vault>/99-Meta/Vault Conventions.md` first, and `<vault>/99-Meta/obsidian-agents.json` if it exists. A vault that keeps its notes in its own language names its folders, properties and status words in that file; resolve them before reading any note. Each falls back to the standard name when the file is missing, unreadable or lacks the key:

| What | Standard | From the mapping |
|---|---|---|
| Work folder | `01-Work/` | `backlog_folder` (for example `01-Backlog`) |
| Type property and work type | `type`, `work` | `type_key`; `work_types` lists the vault's words for a work item (for example `tarea`) |
| Status property | `status` | `status_key` (for example `estado`) |
| Work statuses | `in-progress`, `blocked` | every key of `status_map` whose value is `in-progress` or `blocked` (for example `en-progreso`, `bloqueado`) |
| Decision statuses | `active`, `superseded` | `statuses.decision`, which lists the vault's words in that order (for example `vigente`, `superado`) |
| Decisions folder | `03-Decisions/` | the folder `Vault Conventions.md` names for decisions, else the numbered folder that holds the vault's decision notes (for example `03-Decisiones/`) |
| Date property | `updated` | `updated_key`, else `project_fields.updated` (for example `actualizado`) |

Match status words case-insensitively. When `statuses.decision` does not have exactly two words, ask the user which word means active instead of guessing.

Then edit `<vault>/NOW.md` in place. Change exactly four things and leave every other byte alone, including the Project Snapshot:

1. **Handoff**: read the previous handoff first, then overwrite the body of `## Last Session Handoff`, keeping its heading and blockquote line. Use the layout in [handoff-format.md](./handoff-format.md). Replace the previous handoff, but carry forward each question it left under Blockers / Open questions unless this session answered it; never append history.
2. **Active Work**: rebuild `## Active Work` from the work notes in the work folder whose status property holds an in-progress or blocked word. For a change folder, read `proposal.md`. One line each: a `[[wikilink]]`, the status as the note writes it, and one short phrase. If none, write `- *(No active work items yet)*`.
3. **Active decisions**: rebuild `## Active Non-Negotiable Decisions` from the notes in the decisions folder whose status property holds the active word, same line format. Superseded decisions, and decisions whose status is neither word, never appear. If none, write `- *(No active decisions recorded yet)*`.
4. **Date**: set the date property to today's date in `YYYY-MM-DD`. The table above takes its name in the same order the `maintain-vault` checker uses. Replace that property's value in place; never add a second date property beside it, such as an English `updated` next to `actualizado`.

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
- Keep wikilinks in prose form (`[[Note]]`), not backtick paths, and never put a `[[wikilink]]` inside backticks: Obsidian shows it as code.
- Do not rely on `.base` files; they are for human dashboards.
