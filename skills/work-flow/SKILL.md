---
name: work-flow
description: Creates and moves work items through 01-Work/ in an obsidian-agents vault. Starts lightweight one-file work items from the Work Item template, escalates complex ones into an OpenSpec-inspired change folder (proposal.md, design.md, spec.md, tasks.md) and drives it through propose, apply, verify and archive. On archive, folds the spec delta into 02-Knowledge/ and records or supersedes decisions in 03-Decisions/. Keeps the status vocabulary, the Work.base frontmatter, and the Active Work list in NOW.md in step with every state change. Use when the user says "new task", "add a work item", "track this", "start working on X", "mark X done", "X is blocked", "this is getting big, escalate it", "write a proposal", "propose a change", "apply the change", "verify the change", or "archive the change".
---

# Work Flow

Manages the single work tracker of the vault, `01-Work/`. Small work stays one note; work that meets the escalation criteria becomes a change folder that goes `propose → apply → verify → archive`. Uses plain file operations only; Obsidian CLI and `.base` rendering are never required.

## 1. Locate the vault and load the contract

Try in order and stop at the first that works:

1. Read `vaultPath` from `.obsidian-agents.local.json` in the repository root. It is valid only if `<vaultPath>/NOW.md` and `<vaultPath>/99-Meta/` exist.
2. Otherwise, use the current folder if it contains both `NOW.md` and `99-Meta/`.
3. Otherwise, ask the user for the vault path. Never guess a path or search the disk for one, and never create a vault.

Call the result `<vault>`. Before the first edit, read `<vault>/AGENTS.md`, `<vault>/99-Meta/Vault Conventions.md`, and `<vault>/99-Meta/obsidian-agents.json` if it exists. The status table in Vault Conventions is the vocabulary; if it differs from the one below, the vault's table wins.

### The vault's own words

This skill is written with the standard names. A vault that keeps its notes in another language declares its own names in `99-Meta/obsidian-agents.json`; read and write those instead, everywhere below, and never add a standard property beside the vault's one (such as `updated` next to `actualizado`). Each falls back to the standard name when the file is missing, unreadable or lacks the key:

| Standard | The vault's word |
|---|---|
| `01-Work/` (and `01-Work/Archive/`) | `backlog_folder` (for example `01-Backlog/`, `01-Backlog/Archive/`) |
| `type`, `status`, `updated`, `created` | `type_key`, `status_key`, `updated_key` (else `project_fields.updated`), `created_key` (for example `tipo`, `estado`, `actualizado`) |
| `type: work` | the first word of `work_types` (for example `tarea`); every word there counts as work when reading |
| Work statuses (`ready`, `in-progress`, ...) | the key of `status_map` whose value is that status (for example `en-progreso` for `in-progress`); if several keys share a value, the one the vault's status table lists, else the first |
| Statuses of other types (`active`, `superseded`, ...) | `statuses.<type>`, which lists the vault's words in the standard order given in section 2 (for example `"decision": ["vigente", "superado"]`) |
| `03-Decisions/`, `02-Knowledge/` | the folders `Vault Conventions.md` names for decisions and knowledge, else the numbered folders that hold those notes (for example `03-Decisiones/`) |
| `99-Meta/Templates/` and template names | `templates_folder` and the templates in it (for example `99-Meta/Plantillas/Decisión.md`) |
| Other properties (`closed`, `due`, `area`, `related`, `superseded_by`, ...) | the names the vault's template for that note uses; the standard name when the template has none |

Match status words case-insensitively when reading. When a standard status has no vault word (it is missing from `status_map`, or `statuses.<type>` does not list one word per standard status), ask the user which word to use instead of guessing or writing the English one.

## 2. The contract every operation keeps

These rules keep `Work.base`, `session-sync`, `project-status` and the `maintain-vault` checker working. Check them after every edit.

- **One `type: work` note per unit.** A lightweight item is that note. In a change folder only `proposal.md` has `type: work`; `design.md`, `spec.md` and `tasks.md` stay `type: reference` so `Work.base` lists the change once.
- **Status vocabulary.** Work: `idea` · `ready` · `in-progress` · `blocked` · `done` · `discarded`. Reference (companion files): `active` · `archived`. Spec: `active` · `draft` · `superseded`. Concept: `active` · `draft` · `deprecated`. Decision: `active` · `superseded`. One kebab-case token, never prose; put nuance on the first line of the body.
- **Dates.** `created`, `updated`, `closed`, `date` and `due` are full `YYYY-MM-DD`. Set the date property (`updated`, or the vault's own name for it) to today on every note you touch. Set `due` only for a hard external deadline the user names.
- **`format`.** `note` for a lightweight item, `change-folder` on `proposal.md`.
- **Links.** Quote every wikilink in YAML (`related: ["[[Other Note]]"]`). In prose use `[[wikilinks]]`, never backtick note paths. Inside a change folder, link companions by folder-qualified path with an alias (`[[03-sync-api/design|design]]`), because every change folder has files named `proposal`, `design`, `spec` and `tasks` and a bare `[[design]]` is ambiguous.
- **Stable names.** Never rename a note or folder after creating it. The only move is the escalation in step 5, and it retargets every link first.
- **Milestone status lives on the work note.** `PROJECT.md` lists milestones as `[[wikilinks]]` under `## Milestones` and `NOW.md` names the current milestone by link; never write a checkbox or a status word for a milestone there.
- **No `.base` edits.** The skill never writes to `99-Meta/Bases/` or `99-Meta/Templates/`.

## 3. Pick the operation

| The user wants to | Do |
|---|---|
| Track new work | Step 4 (or step 6 directly when it already meets the escalation criteria) |
| Escalate an existing note | Step 5, then step 6 |
| Shape a change | Step 6, propose |
| Start or continue a change | Step 7, apply |
| Check a change is done | Step 8, verify |
| Close a change | Step 9, archive |
| Start, block, finish or drop a lightweight item | Step 10 (a note with `escalate_on_start: true` goes through step 5 first) |

Every operation that changes a `status` ends with step 11 (NOW.md) and step 12 (check).

### Numbering

Work units are numbered with a two-digit prefix. The next number is one more than the highest `NN` prefix among the direct children of `01-Work/` and `01-Work/Archive/` (notes and folders alike); start at `01`. Use three digits only after `99`. Never reuse a number.

- Lightweight note: `01-Work/NN Short Title.md`. The title is human-readable and becomes the wikilink text.
- Change folder: `01-Work/NN-short-slug/`, lowercase ASCII words joined by hyphens.

## 4. Create a lightweight work item

1. Ask for anything missing: a short title, the goal in one or two sentences, and the area. Default `priority: medium`, `effort: s`, `status: ready`; use `idea` when the user is only capturing a thought and has not committed to doing it.
2. Check the escalation criteria (section "Escalation criteria" below). If any hard trigger applies, say which and offer to start a change folder instead.
3. Copy `<vault>/99-Meta/Templates/Work Item.md` to `<vault>/01-Work/NN Short Title.md`. Fill `status`, `area`, `priority`, `effort`, `created` and `updated` (today), and `related` with any notes the user named. Replace the title comment in the heading with the title, write the goal in place of the Goal comment, and replace the Tasks comment with the first tasks as checkboxes. Remove the `escalate_on_start` comment, and set `escalate_on_start: true` when the user says the item is multi-session or architectural by nature, else leave it `false`. Leave the template's guidance comment in `## Notes` unless the user writes notes. If the user calls the item a milestone or objective, add `- [[NN Short Title]]` under `## Milestones` in `PROJECT.md` (never a checkbox; when a vault made from an older template has no such section, create it after `## Objectives` and leave the existing objectives as they are) and set `updated` there.
4. If the status is `in-progress` or `blocked`, run step 11.

## Escalation criteria

Escalate a work item into a change folder when **any hard trigger** holds, or when **two or more soft signals** hold. Otherwise keep it a single note. The user can always force either way; record their reason on the first line of the body. A note with `escalate_on_start: true` already carries that reason: it needs no first-line text.

Hard triggers:

1. **Behavior contract.** It adds, changes or removes externally visible behavior that a `type: spec` note in `02-Knowledge/` describes, or should describe. The change needs a spec delta.
2. **Decision.** It needs a choice between real alternatives with lasting consequences, or it reverses an `active` decision in `03-Decisions/`.
3. **Multi-session.** It cannot finish in one working session, so the next agent needs the plan written down.

Soft signals:

- `effort: l`, or more than about seven tasks.
- It touches more than one `area`, or more than one component or repository.
- It needs a design discussion before tasks can be listed (data flow, migration, rollback).
- Another work item is blocked on it.

Stay a note when it is a single-session fix, chore or doc edit that changes no recorded behavior and needs no decision. A note that grows past these criteria while in progress is escalated with step 5.

## 5. Escalate an existing note

1. Read the note. Confirm with the user that it meets the escalation criteria, naming the trigger.
2. Create `<vault>/01-Work/NN-short-slug/`, keeping the note's own `NN` so the history stays readable.
3. Build `proposal.md` from `99-Meta/Templates/Change Folder/proposal.md`, carrying over the note's `status`, `area`, `priority`, `effort`, `created`, `due` and `related`; drop `escalate_on_start`, which has done its work. Set `format: change-folder` and `updated` to today. Move the note's goal into `## Why` and its open tasks into `tasks.md` (step 6).
4. Search the vault for links to the note: `[[NN Short Title]]`, `[[NN Short Title|...]]`, `[[01-Work/NN Short Title]]` and embeds. List each one and the replacement `[[01-Work/NN-short-slug/proposal|NN Short Title]]`.
5. Show the user the new folder, the link updates and that the old note will be removed. **Wait for a yes.** Then retarget the links and delete the old note, so `Work.base` shows the unit once. With Obsidian CLI available, `obsidian move` may do the retargeting.
6. Continue with step 6 to fill the remaining files.

## 6. Propose

Goal: a change folder the user can approve before work starts.

1. If the folder does not exist yet, create `01-Work/NN-short-slug/` and copy the four files from `99-Meta/Templates/Change Folder/`.
2. In every file, replace `{{Change Title}}` with the title, set `updated` to today (and `created` on `proposal.md` when the change did not come from an escalated note), and replace the bare companion links (`[[proposal]]`, `[[design]]`, `[[spec]]`, `[[tasks]]`) with folder-qualified aliased links, in YAML (quoted) and in prose.
3. Fill the files:
   - `proposal.md`: `## Why` (the problem, one paragraph), `## Scope` with In and Out of Scope, and `area`, `priority`, `effort`. Keep the Archive Checklist as is.
   - `design.md`: the technical approach, the alternatives weighed, and risks with mitigations. If the change needs a decision, name it here; the decision note is written at archive.
   - `spec.md`: the behavioral delta. Under `## ADDED`, `## MODIFIED` and `## REMOVED`, one GIVEN / WHEN / THEN scenario per bullet. Name the target `02-Knowledge/` spec or concept for each (for example `Target: [[Sync API]]`). Write `- None` under an empty heading.
   - `tasks.md`: ordered, checkable steps that implement the design, written in place of the template's comment, then the template's last two steps (verify against the spec, complete the archive checklist).
4. Set `proposal.md` to `status: ready`, or `idea` if the user is still shaping it. The template's `in-progress` is only for work that starts at once.
5. Show the user the proposal summary, the delta and the tasks, and ask for approval before applying. Adjust the files on feedback.

## 7. Apply

1. Set `proposal.md` to `status: in-progress` and `updated` to today; run step 11.
2. Work the unchecked steps in `tasks.md` in order. Tick each one (`- [x]`) as it is finished, and set `updated` on `tasks.md`. Do the work itself wherever it lives (a code repository, documents); the vault records the plan and progress.
3. When the design changes along the way, update `design.md` and `spec.md` instead of leaving them stale, and tell the user what changed in the plan.
4. When work cannot continue, set `status: blocked`, write the reason as the first line under the title (`> Blocked: waiting for ...`), and run step 11. When unblocked, remove that line and set `in-progress` again.
5. A session can end mid-apply; the change stays `in-progress` and `tasks.md` shows where to resume.

## 8. Verify

1. Check every scenario in `spec.md` against the actual result: run the tests, commands or checks it implies, or inspect the output. Note how each was checked.
2. If all hold, tick the "Verify against spec" step in `tasks.md` and add one line per scenario under it with the evidence (`  - ADDED: offline sync — checked by ...`).
3. If any fails, leave the step unticked, add the failing scenario as a new task above it, and return to step 7. Status stays `in-progress` (or `blocked` if the fix waits on someone else).
4. Do not archive a change whose verify step is unticked unless the user says to; then record that on the first line of `proposal.md`'s body.

## 9. Archive

Goal: the vault's current truth and its *why* reflect the change, and the change is closed. Follow [knowledge-sync.md](./knowledge-sync.md) for the exact edits.

1. **Knowledge** (`02-Knowledge/`): apply each `spec.md` delta to its target spec or concept note. ADDED creates a scenario (or a new note from `99-Meta/Templates/Spec.md` or `Concept.md`); MODIFIED rewrites the scenario in place; REMOVED deletes it, or sets the whole note `superseded` (spec) or `deprecated` (concept) when nothing of it stays true. Set `updated` on each note and add the proposal to its `related`.
2. **Decisions** (`03-Decisions/`): for each decision named in `design.md`, write `03-Decisions/YYYY-MM-DD Title.md` from `99-Meta/Templates/Decision.md` with `status: active` and `date` today. If it reverses an older decision, set that one to `status: superseded` and `superseded_by: "[[YYYY-MM-DD Title]]"` with `updated` today, and never edit its body. Add each decision to the proposal's `related`.
3. **Close**: tick the Archive Checklist in `proposal.md`, set `status: done`, `closed` and `updated` to today. Set `design.md`, `spec.md` and `tasks.md` to `status: archived`, since they now record history and the knowledge notes hold the current truth.
4. Run step 11, including the decisions list.
5. Leave the folder in place. Moving `done` work older than 30 days into `01-Work/Archive/` is the `memory-gardener` subagent's job.
6. Report every note created or changed in `02-Knowledge/` and `03-Decisions/`.

If the user drops a change instead, set `proposal.md` to `status: discarded` with `closed` today, write the reason as the first body line, set the companions to `archived`, and skip knowledge and decisions.

## 10. Lightweight item lifecycle

| Event | Edit on the note |
|---|---|
| Start | `status: in-progress`; when `escalate_on_start: true`, escalate with step 5 before starting |
| Block | `status: blocked`, first body line `> Blocked: <reason>` |
| Unblock | remove the blocked line, `status: in-progress` |
| Finish | tick the done tasks, `status: done`, `closed` today |
| Drop | `status: discarded`, `closed` today, first body line with the reason |

Always set `updated` to today. When a finished lightweight item changed something a `02-Knowledge/` note describes, update that note too (one scenario or sentence) and add the work item to its `related`. If finishing it needs a spec delta or a decision, it met the escalation criteria; say so and offer step 5 before closing.

## 11. Update NOW.md

Whenever a unit enters or leaves `in-progress` or `blocked`, edit `<vault>/NOW.md` in place. Change only these places and leave every other byte alone:

1. **`## Active Work`**: one line per unit whose `status` is `in-progress` or `blocked`, in the form `- [[NN Short Title]] — in-progress: <short phrase>` (for a change folder, `- [[01-Work/NN-short-slug/proposal|Change Title]] — ...`). Add, update or remove only the line for the unit that changed. Remove the `*(No active work items yet)*` placeholder when adding the first line, and restore it when the last line goes.
2. **`## Active Non-Negotiable Decisions`** (archive only): add each new active decision and remove each one that became superseded. Same placeholder rule, with `*(No active decisions recorded yet)*`.
3. The date property in the frontmatter (`updated`, or the vault's own name for it) to today.

Do not touch the Project Snapshot or the `## Last Session Handoff`; `session-sync` close mode writes the handoff. If `NOW.md` would pass 150 lines, shorten the lines you added and tell the user to run `session-sync` close mode.

## 12. Check

1. Re-read the frontmatter of every note you touched: required fields present, status in the vocabulary, dates in `YYYY-MM-DD`, YAML wikilinks quoted, exactly one `type: work` note per unit.
2. If the `maintain-vault` checker is available, run it and report any finding on the notes you touched:

```bash
python3 skills/maintain-vault/scripts/vault_health.py "<vault>"
```

Use the script path relative to this skill's sibling `maintain-vault/` folder if the working directory is elsewhere. If it is absent, say the check was skipped; it is never required.

3. Tell the user what changed: the unit, its old and new status, and every file created, edited or removed.

## Rules

- Ask before removing any note (escalation only) and before superseding a decision the user did not name.
- Never edit a decision's body; only its `status`, `superseded_by` and `updated`.
- Never write to `00-Inbox/`, `99-Meta/Templates/` or `99-Meta/Bases/`. Capturing an inbox item as work creates a new note in `01-Work/`; the user removes the inbox item.
- Never move work into `01-Work/Archive/`; that is `memory-gardener`'s job.
- Keep the change folder files in English or the vault's own language, matching its existing notes.
