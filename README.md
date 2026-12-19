# obsidian-agents

**Obsidian as a local-first backend and project manager for solo work with multiple AI agents.**

## Why This Project Exists

If you work in a team, tools like **Linear** or **Jira** already solve shared project management.
If you are an individual building your own projects, ideas, or business using your own AI accounts and agents (**Antigravity**, **Claude**, **OpenAI/Codex**, **Gemini**, etc.), you need a **local, private, persistent backend** that you fully own.

**`obsidian-agents`** formalizes **Obsidian** as that backend with two first-class consumers:

1. **For You (Local Project Management)**
   - Quickly see the status of every project, its priorities, decisions, and next steps inside your daily tool.
   - Use **Obsidian Bases** for dynamic dashboards and filterable views without relying on external SaaS platforms.

2. **For Your AI Agents (Shared Persistent Memory & State)**
   - A local Markdown-based workspace where different agents—without vendor lock-in—can read shared context and persist memory, progress, decisions, and handoffs consistently.

## Core Pillars

- **Generic Core Template + Interactive Scaffolder Skill**: A two-stage scaffolder skill that first captures and refines your project's **purpose and objectives** through an interactive back-and-forth, and then instantiates a tailored vault structure on top of a reusable generic core (`templates/`).
- **Cross-Agent Compatible Skills**: Standard `skills/<name>/SKILL.md` format discovered automatically by **Antigravity** and **Claude** (and adaptable to any agent supporting Agent Skills).
- **Local Spec-Driven Planning**: An **OpenSpec**-inspired planning workflow (*Explore → Propose → Review → Apply → Verify → Archive*) living 100% locally inside the Obsidian vault.
- **Vault Hygiene & Maintenance Subagents**: Continuous vault health powered by `Hygiene.base` (passive checks) and agent-agnostic hygiene subagents (broken wikilinks, frontmatter compliance, stale state, orphan notes, memory compaction).
- **Real Dogfooding**: This repository itself is managed using a local Obsidian vault as a live test case, keeping only curated, community-ready artifacts in this public repo.

## Documentation

- [AGENTS.md](./AGENTS.md) — Shared multi-agent instructions and conventions (single source of truth; imported by [CLAUDE.md](./CLAUDE.md)).
- [docs/ROADMAP.md](./docs/ROADMAP.md) — Phased project roadmap.

## Current Status

- **Phase 1 (Public repository setup and purpose)**: Completed.
- **Next**: Formalize the generic vault template and bootstrap the local dogfooding vault (**Phase 2** in [docs/ROADMAP.md](./docs/ROADMAP.md)).
