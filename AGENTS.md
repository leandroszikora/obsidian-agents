# AGENTS.md — Multi-Agent Guide (`obsidian-agents`)

This file is the **single source of truth** for instructions shared across all AI agents collaborating in this repository (**Antigravity**, **Claude**, and other compatible agents). `CLAUDE.md` imports this file directly to prevent duplication and drift.

---

## Project Purpose

**`obsidian-agents`** is a **public, open-source** project that formalizes **Obsidian** as a local-first backend and project manager for individuals building their own projects or businesses with their own AI accounts and agents (OpenAI, Anthropic, Gemini, etc.):

1. **For the human**: fast, structured visibility into each project's state (including **Obsidian Bases** views), 100% local and private.
2. **For the agents**: a filesystem-first, persistent, shared space for memory, decisions, domain concepts, planning specs, and project state, portable across agents and providers.

---

## Public vs. Private Separation (Dogfooding)

This repository is **public**. Therefore:

- **In this repository**: only curated, reusable community artifacts belong here (`README.md`, `docs/ROADMAP.md`, `skills/`, `agents/`, `templates/`).
- **In the local Obsidian vault**: loose ideas, working notes, session handoffs (`NOW.md`), and day-to-day operational tracking live locally (using this project itself as a live dogfooding test case).
- **Repo ↔ Vault Binding**: if `.obsidian-agents.local.json` exists in the repo root (gitignored; see `.obsidian-agents.example.json`), read `vaultPath` to locate the project's local Obsidian vault and start by reading `<vaultPath>/NOW.md`.
- **Rule**: never commit personal notes, `.obsidian-agents.local.json`, private paths containing sensitive data, or uncurated brainstorm dumps to this repository.

---

## Repository Structure

```text
obsidian-agents/
├── AGENTS.md                        # Shared instructions (single source of truth)
├── CLAUDE.md                        # Entry point for Claude (imports AGENTS.md)
├── README.md                        # Project overview and purpose
├── .obsidian-agents.example.json    # Example local repo-to-vault binding
├── docs/
│   └── ROADMAP.md                   # Public phased roadmap (milestone summary)
├── skills/                          # Reusable skills (Agent Skills standard: <name>/SKILL.md)
├── agents/                          # Subagent definitions (vault hygiene, maintenance, etc.)
├── templates/
│   └── vault-v0.1/                  # Minimal generic vault template (v0.1)
├── .agents/
│   └── skills -> ../skills          # Auto-discovery for Antigravity
└── .claude/
    └── skills -> ../skills          # Auto-discovery for Claude
```

---

## Multi-Agent Compatibility Rules (Antigravity + Claude + Others)

1. **Filesystem-First, Obsidian-Enhanced**:
   - Never require Obsidian CLI or `.base` rendering for core agent workflows. Agents read/write plain Markdown + YAML frontmatter directly and rely on `NOW.md` for cold-start context.
   - Use Obsidian CLI only as an optional enhancement when available (e.g., safe link-preserving renames).
2. **Common Skills Standard**:
   - Every skill lives in `skills/<name>/SKILL.md` using standard YAML frontmatter (`name`, `description`) and Markdown instructions.
   - Avoid coupling skills to tools or environment variables exclusive to a single agent or provider; when behavior differs between Antigravity and Claude, document expected behavior or fallbacks.
   - Never duplicate skills across `.agents/skills/` and `.claude/skills/`; both directories symlink to `skills/`.
3. **Single Source of Truth**:
   - Edit all shared project rules in `AGENTS.md`.
   - Keep the public milestone plan in `docs/ROADMAP.md` (operational day-to-day work lives in the local vault, not duplicated per-task in `docs/ROADMAP.md`).
4. **Subagents**:
   - Document subagent definitions (e.g., vault hygiene and Base validation) in `agents/` in a runtime-agnostic format, adding minimal adapters only if a specific agent requires them.

---

## Working Conventions

- **Language**: all repository documentation, code, skills, templates, and commit messages **must be written in English** (regardless of the language used in chat with the user).
- **Commits**: clear, descriptive messages using Conventional Commits (`feat:`, `docs:`, `chore:`, `fix:`).
- **Phase Scope**: respect the scope defined in `docs/ROADMAP.md`. Capture exploratory or out-of-scope ideas in the local Obsidian vault before promoting them to the public roadmap.
