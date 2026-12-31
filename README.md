# obsidian-agents

**Obsidian as a local-first backend and project manager for solo work with multiple AI agents.**

## Why This Project Exists

If you work in a team, tools like **Linear** or **Jira** already solve shared project management.
If you are an individual building your own projects, ideas, or business using your own AI accounts and agents (**Antigravity**, **Claude**, **OpenAI/Codex**, **Gemini**, etc.), you need a **local, private, persistent backend** that you fully own.

**`obsidian-agents`** formalizes **Obsidian** as that backend with two first-class consumers:

1. **For You (Local Project Management)**
   - Quickly see the status of every project, its priorities, decisions, and next steps inside your daily tool.
   - Use **Obsidian Bases** (`Work.base`, `Hygiene.base`) for dynamic dashboards and filterable views without relying on external SaaS platforms.

2. **For Your AI Agents (Shared Persistent Memory & State)**
   - **Filesystem-first, Obsidian-enhanced**: works across any agent runtime (Antigravity, Claude, Codex, CI) via plain Markdown on disk, with optional Obsidian CLI enhancements.
   - A single deterministic session bootstrap file (**`NOW.md`**, capped at ~150 lines) gives any agent instant cold-start context and cross-session handoffs without burning tokens.

## Core Design Principles

- **One Canonical Work Unit (`01-Work/`)**: Lightweight work items start as a single note and seamlessly escalate into an **OpenSpec-inspired** change folder (`proposal.md`, `design.md`, `spec.md`, `tasks.md`) only when complexity warrants it—queried together by `Work.base`.
- **Clear Knowledge Boundary**: Current system truth (`type: concept | spec`) lives in `02-Knowledge/`; immutable *why* records (`status: active | superseded`) live in `03-Decisions/`.
- **Progressive Disclosure on Day 1**: The two-stage interactive scaffolder (`init-vault`) first locks down your **Purpose & Objectives** via back-and-forth discovery, then creates a lean core (`00-Inbox`, `01-Work`, `02-Knowledge`, `03-Decisions`, `99-Meta`, `PROJECT.md`, `NOW.md`) without empty boilerplate.
- **Clean Repo ↔ Vault Separation**: A gitignored `.obsidian-agents.local.json` binds your code repository to your local Obsidian vault without leaking private paths.
- **Cross-Agent Compatible Skills**: Standard `skills/<name>/SKILL.md` format discovered automatically by **Antigravity** and **Claude**.
- **Real Dogfooding**: This repository itself is managed using a local Obsidian vault as a live test case, keeping only curated, community-ready artifacts in this public repo.

## Agent Compatibility

- **Plugin install** (skills and subagents together, templates included):
  - Claude Code: `/plugin marketplace add leandroszikora/obsidian-agents`, then `/plugin install obsidian-agents@obsidian-agents`.
  - Antigravity: `agy plugin install <path-to-this-repository>` (or its GitHub URL).
- **Antigravity**: reads `AGENTS.md` and discovers skills via `.agents/skills`. The installed plugin loads subagents from `agents/`.
- **Claude Code**: reads `CLAUDE.md` (which imports `AGENTS.md`), discovers skills via `.claude/skills` and subagents via `.claude/agents`. Claude.ai and Claude Desktop do not read `CLAUDE.md`; skills must be uploaded there manually.
- **Other agents**: any agent that supports `AGENTS.md` and the Agent Skills standard can use the shared `skills/` and `agents/` folders.

> **Windows note**: `.agents/skills`, `.claude/skills`, and `.claude/agents` are symlinks. Enable symlink support before cloning (`git config --global core.symlinks true` plus Developer Mode or admin rights); otherwise they are checked out as plain text files.

## Quick Start

1. **Install the plugin** (skills, subagents and the vault template together):
   - Claude Code: run `/plugin marketplace add leandroszikora/obsidian-agents`, then `/plugin install obsidian-agents@obsidian-agents`.
   - Antigravity: run `agy plugin install https://github.com/leandroszikora/obsidian-agents` (or a local clone's path).
2. **Create a vault**: in an empty folder, ask your agent "create a vault for my project". The [`init-vault`](./skills/init-vault/SKILL.md) skill interviews you about the project's purpose and objectives, writes nothing until you confirm, then builds the vault from [`templates/vault-v1.0/`](./templates/vault-v1.0/) and runs the health checker.
3. **Open it in Obsidian** (optional): the vault is plain Markdown, so any agent works without Obsidian. In Obsidian, open the folder as a vault to use the `99-Meta/Bases/` dashboards.
4. **Work in sessions**: start with "load context" (`session-sync` reads `NOW.md`), track work with "add a work item" (`work-flow`), ask "what's blocked" (`project-status`), and end with "write the handoff" (`session-sync` close mode).
5. **Keep it healthy**: ask "check the vault" (`maintain-vault`) for a report that edits nothing until you say yes.

To see a finished result first, open the fictional [`examples/trail-journal-vault/`](./examples/trail-journal-vault/) vault: a project, one active work item, a concept, a decision and an inbox idea, built from the v1.0 template, with a handoff in `NOW.md`. Its health report is clean.

## Skills

- [`add-section`](./skills/add-section/SKILL.md) — Interviews you about a new vault section's purpose, then creates its numbered folder, registers its type and status vocabulary, adds a template and optional Base, and refuses a reused folder number or type name.
- [`init-vault`](./skills/init-vault/SKILL.md) — Interviews you to confirm the project's purpose, objectives and domain concepts, then creates a lean vault from `templates/vault-v1.0/` in an empty or new folder, offers the repository binding, and runs the health checker.
- [`session-sync`](./skills/session-sync/SKILL.md) — Start mode reads `NOW.md` for a cold start and flags code changes landed after the day of the handoff; close mode overwrites the session handoff, refreshes the active work and decision lists, keeps `NOW.md` within 150 lines, and refreshes `99-Meta/Health.md` when the checker is available.
- [`project-status`](./skills/project-status/SKILL.md) — Answers scoped status questions (blocked, in progress, due soon, changed since a date, decisions about an area) from note frontmatter only.
- [`work-flow`](./skills/work-flow/SKILL.md) — Creates one-file work items, escalates complex ones into change folders (`proposal.md`, `design.md`, `spec.md`, `tasks.md`) that go propose → apply → verify → archive, folds the spec delta into `02-Knowledge/` and decisions into `03-Decisions/` at archive, and keeps `NOW.md` Active Work current.
- [`maintain-vault`](./skills/maintain-vault/SKILL.md) — Audits the vault with a Python checker ([`vault_health.py`](./skills/maintain-vault/scripts/vault_health.py), 12 checks, optional `99-Meta/health.json` and generated `99-Meta/Health.md`), reports findings first, and fixes only after you say yes. An optional [pre-commit hook](./skills/maintain-vault/pre-commit-hook.md) refreshes `99-Meta/Health.md` and blocks commits that add errors.
- [`hub-sync`](./skills/hub-sync/SKILL.md) — Syncs project status from multiple project vaults into a central Hub vault ([`hub_sync.py`](./skills/hub-sync/scripts/hub_sync.py), read-only on project vaults and code repos, extended registry columns with optional vault root/pattern and `.obsidian-agents.local.json` pairing checks, optional per-vault `99-Meta/obsidian-agents.json` mapping, generated project snapshots with an overwrite guard, and an example [`Projects.base`](./skills/hub-sync/Projects.base)).

## Subagents

- [`vault-hygiene`](./agents/vault-hygiene.md) — Read-only subagent that runs [`vault_health.py`](./skills/maintain-vault/scripts/vault_health.py) and returns a ranked report of errors and warnings.
- [`memory-gardener`](./agents/memory-gardener.md) — Keeps `NOW.md` within 150 lines, archives `done` work items older than 30 days into `01-Work/Archive/`, and links superseded decisions; lists every move and asks before editing.
- [`status-reporter`](./agents/status-reporter.md) — Read-only subagent that returns a short brief with wikilinks when a status question needs note bodies.

Each subagent also has a Claude Code copy in [`agents/claude/`](./agents/claude/), because the two programs name their tools differently. In Claude Code, `status-reporter` has no tool that can write. In Antigravity it lists and searches notes through shell commands, so there its instructions and your permission settings keep it read-only.

## Documentation & Templates

- [AGENTS.md](./AGENTS.md) — Shared multi-agent instructions and conventions (single source of truth; imported by [CLAUDE.md](./CLAUDE.md)).
- [docs/ROADMAP.md](./docs/ROADMAP.md) — Phased project roadmap.
- [templates/vault-v1.0/](./templates/vault-v1.0/) — Minimal generic vault template (v1.0), hardened from dogfooding and multi-agent sessions.
- [examples/trail-journal-vault/](./examples/trail-journal-vault/) — Fictional example vault built from the v1.0 template.
- [.obsidian-agents.example.json](./.obsidian-agents.example.json) — Example local Repo ↔ Vault binding file.

## Current Status

- **Phase 1 (Public repository setup and purpose)**: Completed.
- **Phase 2 (Minimal generic template v1.0 & dogfooding vault)**: Completed.
- **Phase 3 (Core multi-agent skills)**: Completed.
- **Phase 4 (Vault hygiene and maintenance subagents)**: Completed.
- **Phase 5 (End-to-end validation and community release)**: Completed (an Obsidian community plugin is a separate follow-up) — see [docs/ROADMAP.md](./docs/ROADMAP.md).

## License

Released under the [MIT License](./LICENSE).
