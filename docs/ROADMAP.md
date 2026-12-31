# Roadmap — `obsidian-agents`

Incremental milestone plan to build a local-first project backend on **Obsidian** designed for solo work with multiple AI agents (**Antigravity**, **Claude**, **OpenAI/Codex**, **Gemini**, etc.).

> **Note on tracking**: `docs/ROADMAP.md` is a manually curated public milestone summary. Day-to-day operational work, active tasks, and session handoffs live in the local dogfooding vault (`01-Work/` and `NOW.md`).

---

## Phase 1 — Public Repository Setup & Purpose *(Completed)*

**Goal**: Establish a clean multi-agent repository foundation and formalize the project's purpose.

- [x] Clone and connect the `leandroszikora/obsidian-agents` repository.
- [x] Set up shared multi-agent instructions (`AGENTS.md` + `CLAUDE.md`).
- [x] Configure shared skill discovery via symlinks (`.agents/skills` and `.claude/skills` -> `skills/`).
- [x] Define the separation between the public repository (curated product) and the local Obsidian vault (dogfooding).
- [x] Document the project purpose in `README.md` and milestone plan in `docs/ROADMAP.md`.
- [x] Align conventions with Claude Code: skill/subagent frontmatter rules, `.claude/agents` discovery, and a shared session workflow.

---

## Phase 2 — Minimal Generic Template (v1.0) & Dogfooding Vault *(Completed)*

**Goal**: Ship a lean vault template grounded in 5 core architecture decisions, validate it by dogfooding `obsidian-agents` across Antigravity + Claude, and harden it from v0.1 to v1.0 from real friction.

### Architecture Decisions Locked In
1. **Single canonical work unit (`01-Work/`)**: lightweight 1-file work item by default; escalates into an OpenSpec-inspired change folder (`proposal.md`, `design.md`, `spec.md`, `tasks.md`) only when complex. Queried together by `Work.base`.
2. **Clear knowledge boundary**: current system truth lives in `02-Knowledge/` (`type: concept | spec`); immutable *why* lives in `03-Decisions/` (`YYYY-MM-DD Title.md`, `status: active | superseded`, `superseded_by`).
3. **Filesystem-first, Obsidian-enhanced**: plain-Markdown `NOW.md` (≤150 lines) serves as the deterministic agent bootstrap & overwritten handoff; Obsidian Bases serve human visual dashboards; Obsidian CLI is an optional bonus.
4. **Repo ↔ Vault binding**: gitignored `.obsidian-agents.local.json` in repo root (plus optional local repo path in the vault's `PROJECT.md` for vault-first sessions).
5. **Lean Day 1 core**: `00-Inbox/`, `01-Work/`, `02-Knowledge/`, `03-Decisions/`, `99-Meta/`, `PROJECT.md`, `NOW.md` — progressive disclosure with zero empty boilerplate.

### Milestones
- [x] Define Repo ↔ Vault binding contract (`.obsidian-agents.example.json` + `.gitignore`).
- [x] Create `templates/vault-v0.1/` (now `templates/vault-v1.0/`) with lean folder core, `PROJECT.md`, `NOW.md`, `99-Meta/Vault Conventions.md`, `Work.base`, `Hygiene.base`, and minimal note templates.
- [x] Bootstrap the local dogfooding vault for `obsidian-agents` and bind it via `.obsidian-agents.local.json`.
- [x] Run real multi-agent sessions (Antigravity + Claude) against the dogfooding vault and refine `templates/` to v1.0 based on real usage.

---

## Phase 3 — Core Multi-Agent Skills *(Completed)*

**Goal**: Implement core skills using the common `skills/<name>/SKILL.md` standard (compatible with Antigravity, Claude, and other agents).

- [x] **Two-Stage Scaffolder Skill (`init-vault`)**:
  1. **Interactive Discovery (back-and-forth)**: interview the user to capture, challenge, and confirm the project's **Purpose** and concrete **Objectives** before creating files.
  2. **Lean Vault Generation**: instantiate `templates/` tailored to the confirmed purpose, seeding `PROJECT.md`, `NOW.md`, and *only* the genuine domain concepts that emerged during discovery (no empty boilerplate).
- [x] **Work & Local Spec Skill (`work-flow`)**: create lightweight work items, escalate complex ones into OpenSpec-inspired change folders (`propose → apply → verify → archive`) by explicit escalation criteria, and keep `02-Knowledge/`, `03-Decisions/`, and `NOW.md` Active Work in sync.
- [x] **Session Sync Skill (`session-sync`)**: enforce the `NOW.md` cold-start read budget and cleanly overwrite the session handoff at wrap-up.
- [x] **Project Status Skill (`project-status`)**: answer scoped status questions (blocked, in progress, due soon, changed since a date, decisions about an area) from note frontmatter only.
- [x] **Status Reporter Subagent (`status-reporter`)**: return a short, linked brief for status questions that need note bodies; read-only.
- [x] **Add Section Skill (`add-section`)**: interview for a new vault section's purpose, then create its numbered folder, type and status vocabulary, template, and optional Base; refuse reused folder numbers or type names.
- [x] **Hub Sync Skill & Project Vault Contract (`hub-sync`)**: expose Hub fields in `PROJECT.md` frontmatter (`name`, `status`, `phase`, `next`, `updated`, `repo`), optional `99-Meta/obsidian-agents.json` per-vault mapping, extended registry columns (`Name`, `Key`, `Vault Path`, `Code Path`, `Project`, `Remote`) with optional root/pattern layout and `.obsidian-agents.local.json` pairing checks, read-only stdlib Python sync script writing guarded project snapshot notes into a Hub vault, and an example `Projects.base`.
- [x] Verify end-to-end compatibility in both Antigravity and Claude Code (headless runs; Claude.ai/Desktop via manual skill upload is a secondary target, not covered).

---

## Phase 4 — Vault Hygiene & Maintenance Subagents *(Completed)*

**Goal**: Automate ongoing vault care so it stays clean and reliable under heavy multi-agent usage.

- [x] **Vault Health Checker & Skill (`maintain-vault`)**: a stdlib-only Python checker (`vault_health.py`, 12 checks, `--json` report at `99-Meta/health.json`, `--note` generated `99-Meta/Health.md` with overwrite guard, `--strict` for hooks, honors the optional `99-Meta/obsidian-agents.json` property-name mapping, its per-type `statuses`, `stateless_types` and `templates_folder`, and Obsidian's Templates folder, escaped table aliases, and links into gitignored folders, which it never walks or reads) plus a skill that audits broken wikilinks, missing frontmatter, prose statuses, invalid dates, backtick paths that should be wikilinks, orphan notes, stale living notes, aging inbox items, and literal secrets (report first and confirm before modifying), complementing `Hygiene.base` via `99-Meta/Health View.md`. Includes an optional pre-commit hook and automatic refresh in `session-sync` close mode.
- [x] **Vault Hygiene Subagent (`vault-hygiene`)**: read-only agent that runs the checker and returns a ranked report.
- [x] **Memory Gardener / State Compactor Subagent (`memory-gardener`)**: keep `NOW.md` under its 150-line budget, archive `done` work items older than 30 days into `01-Work/Archive/`, and ensure superseded decisions are properly linked (lists every move and asks first).
- [x] Define execution routines (on demand, at session close, and at milestone close) in `templates/vault-v1.0/99-Meta/Vault Conventions.md`.

---

## Phase 5 — End-to-End Validation & Community Release *(Completed)*

**Goal**: Validate the complete workflow on real projects and make it easy for the community to adopt.

- [x] Run end-to-end multi-agent workflows across multiple real solo projects (three real vaults; the confirmed failures are tracked as follow-up fixes).
- [x] Polish documentation, examples, and quick-start guides for the community (README quick start, the fictional `examples/trail-journal-vault/`, and a link and command check against the current skills).
- [x] Package as an easy-to-install plugin/bundle for local environments (Claude Code and Antigravity agent plugins over the root `skills/` and `agents/`; an Obsidian community plugin is a separate follow-up).

---

## Phase 6 — Obsidian Community Plugin *(In Progress)*

**Goal**: Surface `obsidian-agents` project state and live vault health directly inside Obsidian through a small, read-only community plugin in its own repository.

- [x] Share the `vault_health.py` test cases as self-contained folders with expected findings (`skills/maintain-vault/tests/cases/`) so a second implementation can verify exact parity with the Python checker.
- [ ] Build the read-only Obsidian side panel (working name **Project Brief**) in its own repository: project header (`PROJECT.md`), active and blocked work (`01-Work/`), last handoff and age (`NOW.md`), active decisions (`03-Decisions/`), and live health findings matching the 12 `vault_health.py` rules on every shared case, using Obsidian's API only (desktop and mobile, no Node calls, no network, no note writes).
- [ ] Trial the plugin in a real `obsidian-agents` vault across multiple sessions and fix any issues found.
- [ ] Prepare and publish the first community release (README, example-vault screenshots, release workflow, final plugin name/id, and license).
