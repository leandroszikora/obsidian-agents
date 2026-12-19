# Roadmap — `obsidian-agents`

Incremental plan to build a local-first project backend on **Obsidian** designed for solo work with multiple AI agents (**Antigravity**, **Claude**, **OpenAI/Codex**, **Gemini**, etc.).

---

## Phase 1 — Public Repository Setup & Purpose *(Completed)*

**Goal**: Establish a clean multi-agent repository foundation and formalize the project's purpose.

- [x] Clone and connect the `leandroszikora/obsidian-agents` repository.
- [x] Set up shared multi-agent instructions (`AGENTS.md` + `CLAUDE.md`).
- [x] Configure shared skill discovery via symlinks (`.agents/skills` and `.claude/skills` -> `skills/`).
- [x] Define the separation between the public repository (curated product) and the local Obsidian vault (working ideas, notes, and dogfooding).
- [x] Document the project purpose in `README.md` and phased plan in `docs/ROADMAP.md`.

---

## Phase 2 — Generic Vault Template, Local Planning Model (OpenSpec) & Dogfooding Vault *(Next)*

**Goal**: Formalize the generic vault core (distilled from battle-tested local vaults) and validate it by creating the first local vault to manage this project itself.

- [ ] Formalize the **generic vault core** in `templates/`:
  - `00-Inbox/` (quick capture and cross-session handoffs).
  - **Purpose & Objectives** (project north star and success criteria).
  - **Status** (live dashboard/roadmap powered by embedded Obsidian Bases views).
  - **Decisions** (`YYYY-MM-DD Title.md`, recording *why* decisions were made).
  - **Concepts** (domain glossary and mental models providing shared context for both human and agents).
  - **Local Planning & Specs** (an **OpenSpec**-inspired workflow: *Explore → Propose → Review → Apply → Verify → Archive*, with `proposal`, living/delta `specs`, `design`, and `tasks` stored 100% locally in Markdown + frontmatter).
  - `99-Meta/` (vault conventions, MOC, note templates, and Obsidian Bases including a continuous hygiene base).
- [ ] Define the data contract (YAML frontmatter schema, controlled `kebab-case` status vocabularies, ISO `YYYY-MM-DD` dates, quoted wikilinks in YAML, living notes vs. immutable snapshots).
- [ ] Create the **local dogfooding vault** to manage `obsidian-agents` and move working ideas, concepts, and operational tracking there.

---

## Phase 3 — Core Multi-Agent Skills

**Goal**: Implement core skills using the common `skills/<name>/SKILL.md` standard (compatible with Antigravity, Claude, and other agents).

- [ ] **Two-Stage Scaffolder Skill (`init-vault`)**:
  1. **Interactive Discovery (back-and-forth)**: interview the user to capture, challenge, and confirm the project's **purpose** and concrete **objectives** before creating any files.
  2. **Vault Generation**: instantiate a tailored vault structure from the generic core (`templates/`), including domain folders, initial **Concepts**, **Status**, **Decisions**, **Planning/Specs**, Bases, and templates.
- [ ] **Local Spec-Driven Planning Skill (OpenSpec-inspired)**: manage the change lifecycle (`propose`, `apply`, `verify`, `archive`) directly inside the Obsidian vault, synced with Obsidian Bases views.
- [ ] **State & Memory Sync Skill (`project-sync`)**: fast context loading at session start and structured persistence of progress, decisions, and agent handoffs.
- [ ] Verify end-to-end compatibility in both Antigravity and Claude.

---

## Phase 4 — Vault Hygiene & Maintenance Subagents

**Goal**: Automate ongoing vault care so it stays clean and reliable under heavy multi-agent usage.

- [ ] **Agent-Agnostic Vault Hygiene Subagent / Skill (`maintain-vault`)**: audit broken wikilinks, missing frontmatter, prose statuses, invalid dates, backtick paths that should be wikilinks, orphan notes, stale status, and aging inbox items (report first and confirm before modifying), complementing the continuous hygiene Base.
- [ ] **Memory Gardener / State Compactor Subagent**: summarize long session logs, archive closed changes/items, and keep startup context lean.
- [ ] Define execution routines (on-demand, milestone close, or scheduled).

---

## Phase 5 — End-to-End Validation & Community Release

**Goal**: Validate the complete workflow on real projects and make it easy for the community to adopt.

- [ ] Run a real multi-agent workflow (Antigravity + Claude sharing the same local Obsidian vault).
- [ ] Polish documentation, examples, and quick-start guides for the community.
- [ ] Package as an easy-to-install plugin/bundle for local environments.
