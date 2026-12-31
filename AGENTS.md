# AGENTS.md — Multi-Agent Guide (`obsidian-agents`)

This file is the single source of truth for instructions shared by every AI agent working in this repository (Antigravity, Claude Code, and other compatible agents). `CLAUDE.md` imports this file so the rules never drift between agents.

---

## Project Purpose

`obsidian-agents` is a public, open-source project that formalizes Obsidian as a local-first backend and project manager for individuals building their own projects or businesses with their own AI accounts and agents (OpenAI, Anthropic, Gemini, etc.). It has two first-class consumers:

1. **The human**: fast, structured visibility into each project's state (including Obsidian Bases views), fully local and private.
2. **The agents**: a filesystem-first, persistent, shared space for memory, decisions, domain concepts, planning specs, and project state, portable across agents and providers.

---

## Public vs. Private Separation (Dogfooding)

This repository is public.

- **This repository** holds only curated, reusable community artifacts: `README.md`, `docs/ROADMAP.md`, `skills/`, `agents/`, `templates/`, `examples/`.
- **The local Obsidian vault** holds loose ideas, working notes, session handoffs (`NOW.md`), and day-to-day operational tracking. The project manages itself through this vault as a live dogfooding test case.
- Do not commit personal notes, `.obsidian-agents.local.json`, private or machine-specific paths, or uncurated brainstorm dumps to this repository.

### Repo ↔ Vault Binding

The vault path is machine-specific, so it lives in the gitignored `.obsidian-agents.local.json` at the repository root (copy `.obsidian-agents.example.json` to create it).

- If the file exists, read `vaultPath` from it, then read `<vaultPath>/NOW.md` for cold-start context.
- Before creating or editing notes in the vault, read `<vaultPath>/AGENTS.md` and `<vaultPath>/99-Meta/Vault Conventions.md`. They are not loaded automatically when you work from this repository, and they define the frontmatter and wikilink contract.
- If the file does not exist and a task needs the vault, ask the user for the path instead of guessing. Do not create a vault in an arbitrary location.

---

## Repository Structure

```text
obsidian-agents/
├── AGENTS.md                        # Shared instructions (single source of truth)
├── CLAUDE.md                        # Entry point for Claude Code (imports AGENTS.md)
├── LICENSE                          # MIT license
├── README.md                        # Project overview and purpose
├── .obsidian-agents.example.json    # Example local repo-to-vault binding
├── docs/
│   └── ROADMAP.md                   # Public phased roadmap (milestone summary)
├── skills/                          # Reusable skills (Agent Skills standard: <name>/SKILL.md)
│   ├── add-section/                 # Interview-driven new numbered vault section
│   │   └── SKILL.md
│   ├── hub-sync/                    # Read-only multi-vault sync, layout/pairing checks, and Hub snapshots
│   │   ├── SKILL.md
│   │   ├── Projects.base            # Example Hub dashboard across project snapshots
│   │   ├── scripts/hub_sync.py      # Read-only sync & layout/binding checker (Python 3 stdlib)
│   │   └── tests/                   # Unit tests with English/Spanish fixture vaults and layout checks
│   ├── init-vault/                  # Two-stage scaffolder: discovery interview, then lean vault from the template (SKILL.md, discovery-guide.md)
│   ├── maintain-vault/              # Vault health audit: report first, fix only after a yes
│   │   ├── SKILL.md
│   │   ├── pre-commit-hook.md       # Optional git hook for vaults kept in git
│   │   ├── scripts/vault_health.py  # Read-only checker (Python 3 stdlib), 12 checks
│   │   └── tests/                   # Unit tests and shared case folders (cases/<name>/vault + expected.json)
│   ├── project-status/              # Scoped status answers from frontmatter only
│   │   └── SKILL.md
│   ├── session-sync/                # Session start/close: NOW.md cold start and handoff
│   │   ├── SKILL.md
│   │   └── handoff-format.md
│   └── work-flow/                   # Work items, change folders (propose/apply/verify/archive), knowledge sync
│       ├── SKILL.md
│       └── knowledge-sync.md
├── agents/                          # Subagent definitions (<name>.md), with Antigravity tool names
│   ├── claude/                      # The same subagents for Claude Code: only the tools line differs
│   ├── tests/                       # Checks that both copies of each subagent stay in step
│   ├── memory-gardener.md           # NOW.md budget, 30-day work archiving, superseded decision links (asks first)
│   ├── status-reporter.md           # Read-only linked status brief from note bodies
│   └── vault-hygiene.md             # Read-only audit: runs vault_health.py, returns a ranked report
├── templates/
│   └── vault-v1.0/                  # Minimal generic vault template (v1.0)
├── examples/
│   └── trail-journal-vault/         # Fictional example vault built from the v1.0 template
├── .claude-plugin/                  # Claude Code plugin.json (lists agents/claude/) and marketplace.json (root is the plugin)
├── .antigravity-plugin/             # Antigravity plugin.json (same root skills/ and agents/)
├── .agents/
│   └── skills -> ../skills          # Discovery for Antigravity
└── .claude/
    ├── skills -> ../skills          # Discovery for Claude Code skills
    └── agents -> ../agents/claude   # Discovery for Claude Code subagents
```

---

## Multi-Agent Compatibility Rules

### Filesystem-First, Obsidian-Enhanced

- Core agent workflows must not require Obsidian CLI or `.base` rendering. Agents read and write plain Markdown + YAML frontmatter directly and rely on `NOW.md` for cold-start context.
- Use Obsidian CLI only as an optional enhancement when available (e.g., safe link-preserving renames).

### Skills

Every skill lives in `skills/<name>/SKILL.md`: YAML frontmatter followed by Markdown instructions. Agents load only `name` and `description` up front and decide whether to activate a skill from the description alone, so both fields must be precise.

- `name`: lowercase letters, digits, and hyphens; at most 64 characters; identical to the skill's folder name.
- `description`: at most 1024 characters, written in the third person, stating both **what** the skill does and **when** to use it with concrete triggers (e.g., "Use when the user asks to create a new vault or bootstrap a project").
- Keep `SKILL.md` focused (aim for under ~500 lines). Move long references, examples, and schemas into supporting files inside the skill folder and link them with relative paths, one level deep.
- Do not couple skills to tools, environment variables, or features exclusive to one agent. Prefer plain file operations on the vault. When behavior must differ between agents, document the expected behavior and a fallback in the skill.
- Agent-specific frontmatter fields (e.g., Claude Code's `allowed-tools`) are allowed only if other agents can safely ignore them.
- Never copy skills into `.agents/skills/` or `.claude/skills/`; both are symlinks to `skills/`.

### Subagents

Every subagent has two copies that differ only in their `tools` line. Tool names belong to each program, and Antigravity refuses to start an agent that lists a name it does not know, so one list cannot serve both:

- `agents/<name>.md`: Antigravity, which loads plugin agents only from this folder.
- `agents/claude/<name>.md`: Claude Code.

Both use the same format:

```markdown
---
name: vault-hygiene            # lowercase-hyphenated, matches the file name
description: Audits an Obsidian vault for ... Use when ...
tools: [Read, Grep, Glob]      # YAML list (Antigravity rejects a comma string), here for Claude Code
---

System prompt for the subagent: role, scope, step-by-step procedure, and output format.
```

- Make every edit to a subagent in both copies, then run `python3 -m unittest discover -s agents/tests`, which fails when they drift.
- Always list `tools`. In Claude Code, leaving it out gives the subagent every tool, including those that write.
- For Antigravity, use `read_file`, `edit_file`, `write_file` and `run_command`. It has no separate listing or search tool, so a subagent that lists or searches needs `run_command`. That command can also write, so a read-only subagent must say in its body that it runs only commands that print. `agy plugin validate` does not report an unknown tool name; start the agent with `agy --agent <name>` to check one.
- Claude Code finds its copies through the `.claude/agents` symlink in this repository, and through the `agents` list in `.claude-plugin/plugin.json` when installed as a plugin. Add a new subagent to that list.
- Agents without file-based subagent discovery use `agents/<name>.md` as the specification and load its body as the subagent's instructions.
- In the body, describe actions ("read the note", "search for wikilinks") rather than agent-specific tool names where possible.

### Single Source of Truth

- Edit shared project rules only in `AGENTS.md`. `CLAUDE.md` holds only Claude-specific notes.
- Keep the public milestone plan in `docs/ROADMAP.md`. Day-to-day operational work lives in the local vault and is not duplicated per task in `docs/ROADMAP.md`.

---

## Working Conventions

- **Language**: write all repository documentation, code, skills, templates, and commit messages in English, regardless of the language used in chat with the user.
- **Commits**: Conventional Commits (`feat:`, `docs:`, `chore:`, `fix:`) with clear, descriptive messages. Commit only when the user asks or approves; never push, force-push, or rewrite history without explicit confirmation.
- **Phase scope**: work within the current phase in `docs/ROADMAP.md`. If a task or idea falls outside it, capture it in the local vault (see "Repo ↔ Vault Binding") and tell the user, rather than implementing it or adding it to the public roadmap on your own.

### Session Workflow

1. **Start**: read `docs/ROADMAP.md` for the current phase, then follow "Repo ↔ Vault Binding" to load `NOW.md`.
2. **Work**: keep changes scoped to the request; ask when requirements are ambiguous instead of assuming.
3. **Finish**: a task is done when
   - changes are in English and follow the conventions above;
   - links, paths, and the structure tree in this file still match reality (update them if you added or moved files);
   - completed milestones are checked off in `docs/ROADMAP.md`;
   - the `## Last Session Handoff` section of `<vaultPath>/NOW.md` is overwritten (if the vault is bound);
   - you have summarized what changed and any open questions for the user.
