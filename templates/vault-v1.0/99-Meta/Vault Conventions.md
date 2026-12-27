---
type: reference
status: active
updated: YYYY-MM-DD
---

# Vault Conventions

This document is the data contract shared by the human, Obsidian Bases, and all AI agents working in this vault.

---

## 1. Folder Structure (Lean Core)

- **Folders**: ASCII, numbered prefixes (`00-Inbox`, `01-Work`, `02-Knowledge`, `03-Decisions`, `99-Meta`).
- **Notes**: Human-readable titles (which are also the `[[wikilink]]` text). Treat filenames as stable IDs; avoid casual renames outside Obsidian CLI.

| Folder | Role |
|---|---|
| `00-Inbox/` | Quick human capture only. Never place agent session handoffs here. |
| `01-Work/` | Single canonical unit of work. Lightweight 1-file notes by default; complex changes escalate to a subfolder (`proposal.md`, `design.md`, `spec.md`, `tasks.md`). `01-Work/Archive/` holds archived `done` work items (not a change folder). |
| `02-Knowledge/` | Current system truth: domain concepts (`type: concept`) and living system specs (`type: spec`). |
| `03-Decisions/` | Immutable *why* records (`YYYY-MM-DD Title.md`). Never silently edited when reversed—create a new decision and mark the old one `superseded`. |
| `99-Meta/` | Vault conventions, generated health report (`Health.md`), combined health view (`Health View.md`), Obsidian Bases (`Bases/`), and note templates (`Templates/`). |

---

## 2. Minimal YAML Frontmatter

All structured metadata lives in YAML frontmatter—do not duplicate metadata badges (`**Status:** ...`) in the note body.

### Required on every note
```yaml
type: work | concept | spec | decision | project | state | reference
status: <controlled kebab-case token, see table below>
updated: YYYY-MM-DD
```

### Optional / Type-Specific Properties
```yaml
created: YYYY-MM-DD
date: YYYY-MM-DD               # decision date
due: YYYY-MM-DD                # hard external deadline only (never wishful dates)
closed: YYYY-MM-DD             # when a work item finishes or is discarded
area: <project-specific-slug>  # e.g., core, ui, infra, docs
priority: high | medium | low  # work items
effort: s | m | l              # work items
format: note | change-folder   # work items (default: note)
escalate_on_start: true | false  # work items: escalate to a change folder when work starts (default: false)
nature: living | snapshot      # optional: living notes vs immutable snapshots
related: ["[[Other Note]]"]    # ALWAYS quote wikilinks in YAML
superseded_by: "[[New Decision]]"  # required when status: superseded
```

### Controlled `status` Vocabulary (kebab-case, no spaces)

| `type` | Allowed `status` values |
|---|---|
| `work` | `idea` · `ready` · `in-progress` · `blocked` · `done` · `discarded` |
| `concept` | `active` · `draft` · `deprecated` |
| `spec` | `active` · `draft` · `superseded` |
| `decision` | `active` · `superseded` |
| `project` | `active` · `paused` · `archived` |
| `state`, `reference` | `active` · `archived` |

**Rules enforced by `Hygiene.base`:**
1. **`status` must be a single kebab-case token with no spaces.** Put nuance on the first line of the note body, never inside `status`.
2. **Dates must be full ISO `YYYY-MM-DD`.** Partial dates like `2026-12` are treated as text by Obsidian Bases and break sorting/date math.
3. **YAML wikilinks must be quoted** (`"[[Note Name]]"`). Unquoted `[[Note Name]]` parses as nested YAML arrays and breaks backlinks.
4. **In prose, link notes with `[[wikilinks]]`**, not backtick file paths. Reserve backticks for code files, CLI commands, and property names. A `[[wikilink]]` inside backticks shows as code, not as a link.

---

## 3. Scalable Work Units (`01-Work/`)

There is **one** work tracker: `01-Work/`.

- **Default (Lightweight Note)**: `01-Work/01 Short Title.md` using `Templates/Work Item.md` (`type: work`, `format: note`).
- **Escalation (OpenSpec-Inspired Change Folder)**: When a task is multi-session or architectural, promote it to a folder `01-Work/01-short-slug/` containing:
  - `proposal.md` (`type: work`, `format: change-folder` — carries the frontmatter queried by `Work.base`)
  - `design.md` (technical approach and trade-offs)
  - `spec.md` (behavioral delta: `ADDED / MODIFIED / REMOVED`)
  - `tasks.md` (step-by-step verification checklist)
- **Milestone status lives in one place**: the milestone's work note in `01-Work/`. `PROJECT.md` lists milestones as `[[wikilinks]]` to those notes, never as checkboxes, and `NOW.md` names the current one by link, so no summary can drift from the note.
- **Planned multi-session work**: set `escalate_on_start: true` on the note when it is created. `work-flow` escalates it to a change folder when it starts, with no forced reason line.
- **Archive / Close**: When a change folder completes, fold any lasting behavioral changes into `02-Knowledge/` (`type: spec` or `concept`), record any architectural *why* in `03-Decisions/`, and set `status: done` + `closed: YYYY-MM-DD` on `proposal.md`. Completed (`status: done`) work items older than 30 days can be moved into `01-Work/Archive/` by the `memory-gardener` subagent (which lists every move and asks first).

---

## 4. `NOW.md` Cold-Start & Handoff Protocol

- `NOW.md` is the **only** file an agent must read at session start.
- Keep it **under ~150 lines**.
- Overwrite `## Last Session Handoff` in place at the end of every session. Carry forward every question the previous handoff left open unless the session answered it; name the agent as `Claude Code`, `Antigravity`, `Codex` or `Human`.
- At session start, compare the handoff date with the code repository's history: commits or merged pull requests that landed after that day, other than the one that brought the handoff itself, mean the handoff may be stale.
- Only list **active** (`status: active`) non-negotiable decisions—remove superseded decisions immediately so agents never follow stale rules.

---

## 5. Hub Contract (Multi-Vault Sync)

When a vault is tracked from a high-level Hub vault via `hub-sync`, it exposes its summary through `PROJECT.md` frontmatter:

```yaml
type: project
name: "Project Name"
status: active          # active | paused | archived
phase: "Phase 2"        # current milestone or phase
next: "Short next step" # one-line next action
updated: YYYY-MM-DD
repo: "owner/repo"      # optional repository slug or URL (never a private local path if shared)
```

### Optional Per-Vault Mapping (`99-Meta/obsidian-agents.json`)

Vaults that use a different backlog folder, localized frontmatter keys, or a custom status vocabulary can include `99-Meta/obsidian-agents.json` so `hub-sync` reads them without renaming existing folders or notes:

```json
{
  "project_note": "PROJECT.md",
  "backlog_folder": "01-Work",
  "type_key": "type",
  "work_types": ["work"],
  "status_key": "status",
  "status_map": {
    "idea": "idea",
    "ready": "ready",
    "in-progress": "in-progress",
    "blocked": "blocked",
    "done": "done",
    "discarded": "discarded"
  }
}
```

Every key is optional and falls back to the standard `obsidian-agents` defaults above. `status_map` maps vault-local status tokens (matched case-insensitively) to the canonical work vocabulary (`idea`, `ready`, `in-progress`, `blocked`, `done`, `discarded`).

Three more keys are not read by `hub-sync`. `statuses` lists the allowed statuses of other types in the vault's own words, in the standard order of that type's vocabulary (for example `"decision": ["vigente", "superado"]`); the health checker (`maintain-vault`) checks notes against it, and `session-sync`, `work-flow` and `memory-gardener` use the order to tell `active` from `superseded`. `stateless_types` lists types that carry no status, such as concept or MOC notes in a vault whose conventions give them none; the health checker does not require `status` on them. `templates_folder` names a template folder for the health checker to skip besides `99-Meta/Templates/` (the folder set in Obsidian's Templates plugin is skipped as well). Keep non-work statuses out of `status_map`: `hub-sync` accepts only the work vocabulary there.

---

## 6. Maintenance & Execution Routine

Keep the vault healthy by running maintenance at three cadences:

| Cadence | What to run | Goal |
|---|---|---|
| **On demand** | `vault-hygiene` (read-only ranked report) or `maintain-vault` (interactive fixes after confirmation) | Catch broken links, frontmatter drift, or accidental secrets after bulk edits or whenever the vault feels noisy. |
| **At session close** | `session-sync` close mode (plus optional `vault-hygiene` or git pre-commit hook with `vault_health.py --strict`) | Overwrite `## Last Session Handoff`, refresh active work and decisions, keep `NOW.md` within 150 lines, and catch new errors before they pile up. |
| **At milestone close** | `vault-hygiene` followed by `memory-gardener` (review and confirm its proposal before any move or edit) | Compact `NOW.md`, archive `done` work items older than 30 days into `01-Work/Archive/`, and link any unlinked superseded decisions. |
