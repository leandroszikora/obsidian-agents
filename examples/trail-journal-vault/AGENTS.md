# AGENTS.md — Vault Operating Guide

This file is the single source of truth for any AI agent (**Antigravity**, **Claude**, **OpenAI/Codex**, **Gemini**, etc.) operating on this Obsidian vault.

## Session Start (Cold-Start Protocol)

1. Read `NOW.md` first — it is the deterministic bootstrap file (capped at ~150 lines) containing the project summary, active work, non-negotiable active decisions, and the last session handoff.
2. Do **not** scan the entire vault upfront. Lazy-load notes from `01-Work/`, `02-Knowledge/`, and `03-Decisions/` only when needed for the current task.
3. Read `99-Meta/Vault Conventions.md` before creating or modifying notes so you follow the YAML frontmatter and wikilink contract.

## Skills

This vault holds no skills of its own. The workflows (`session-sync`, `work-flow`, `project-status`, `maintain-vault`, `init-vault`) live in the `obsidian-agents` repository under `skills/`, and an agent finds them only when it runs from that repository or has them installed. If your agent lists no such skills, ask the user where their `obsidian-agents` copy is, or follow the steps of this guide by hand with plain file edits.

## Folder Map

- `00-Inbox/` — Quick human capture only (never put agent session handoffs here).
- `01-Work/` — Single canonical unit of work. Lightweight items are 1 Markdown note; complex changes escalate into a subfolder (`proposal.md`, `design.md`, `spec.md`, `tasks.md`). `01-Work/Archive/` holds archived `done` work items (not a change folder).
- `02-Knowledge/` — Current system truth (`type: concept` for domain glossary/mental models, `type: spec` for living system behavior).
- `03-Decisions/` — Immutable *why* records (`YYYY-MM-DD Title.md`, `status: active | superseded`).
- `99-Meta/` — Vault conventions, generated health report (`Health.md`), combined health view (`Health View.md`), Obsidian Bases (`Work.base`, `Hygiene.base`), and note templates.

## Key Rules

- **Filesystem-first**: Always keep `NOW.md` accurate in plain Markdown. Obsidian Bases are for human dashboards; agents must never depend on `.base` rendering.
- **One source of truth for work**: Change item status on the work note itself (`01-Work/`), never only in a summary.
- **No silent rewrites of decisions**: When a decision changes, create a new decision note and mark the old one `status: superseded` with `superseded_by: "[[New Decision]]"`.
- **Avoid casual renames**: Treat note filenames as stable IDs so direct filesystem edits do not break `[[wikilinks]]`. If Obsidian CLI is available, prefer `obsidian rename` / `obsidian move`.
- **Session close**: Overwrite the `## Last Session Handoff` section in `NOW.md` and keep `NOW.md` under ~150 lines.
