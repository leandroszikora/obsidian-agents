---
name: init-vault
description: Creates a new obsidian-agents project vault in two stages. First it interviews the user to capture, challenge and confirm the project's purpose, concrete objectives, non-goals, phase and next step, and writes nothing until the user confirms. Then it copies templates/vault-v1.0 into a confirmed empty or new folder, fills PROJECT.md (including the Hub fields name, status, phase, next, updated and repo) and NOW.md, seeds 02-Knowledge only with the domain concepts that came up in the interview, offers to write the repository's .obsidian-agents.local.json binding when run from a code repo, and runs the vault health checker if present. Refuses to write into a folder that already has contents. Use when the user says "create a vault", "init a vault", "bootstrap a project vault", "set up obsidian-agents for this project", "scaffold a new project in Obsidian", or "start a new project vault".
---

# Init Vault

Turns a project idea into a lean, working vault. Stage 1 is a conversation and writes nothing. Stage 2 copies the template and fills it with what Stage 1 confirmed, and nothing else. Uses plain file operations; Obsidian and its CLI are never required.

## 0. Find the template

The template is `templates/vault-v1.0/` in the `obsidian-agents` repository (from this skill's folder: `../../templates/vault-v1.0/`). Installed as a plugin, the whole repository is the plugin root, so the same relative path resolves from the installed skill folder, with no dependency on the user's working directory. It is valid only if it contains `PROJECT.md`, `NOW.md` and `99-Meta/Vault Conventions.md`. If it is not there, ask the user where their copy of `obsidian-agents` or its installed plugin is. Never rebuild the template from memory.

Call it `<template>`. Read `<template>/AGENTS.md` and `<template>/99-Meta/Vault Conventions.md` before Stage 2; they define the frontmatter and wikilink contract the new notes must follow.

## Stage 1 — Discovery (write nothing)

Interview the user back and forth. Ask two or three questions at a time, never a long form. Follow [discovery-guide.md](./discovery-guide.md) for the questions, the challenges to raise and the concept test. Capture:

1. **Name**: the project's display name (the Hub `name`).
2. **Purpose**: 2–4 sentences: why it exists, who it is for, what problem it solves.
3. **Objectives**: 1–5 concrete outcomes, each one you could later check off as done or not done.
4. **Non-goals**: at least one thing the project deliberately does not do. If the user has none after one prompt, the section is left out.
5. **Phase and next step**: the current milestone or phase (Hub `phase`) and one short next action (Hub `next`).
6. **Domain concepts**: terms that came up and that the project's notes will keep using. Keep only those that pass the concept test in the guide. Zero is a valid answer.
7. **Repository**: whether the project has a code repository, and its public slug or URL (Hub `repo`), if any. Never record a private local path in `repo`.
8. **Vault path**: where the vault goes. Ask for it; never guess or pick a default location.

Challenge, do not transcribe: when an answer is vague, a slogan, a list of features, or an objective that cannot be checked, say why and propose a sharper version for the user to accept or change.

### Confirm

When every item has an answer, show one summary in the format of the guide's "Confirmation summary", including the exact files Stage 2 will write. Ask the user to confirm or correct it. Repeat until they confirm. **Do not create any folder or file before an explicit yes.**

## Stage 2 — Generate

### 1. Check the target folder (hard stop)

Resolve `<vault>` to an absolute path (expand `~`), then check it on disk:

- **Exists and has any entry** (files, folders or hidden files such as `.obsidian/` or `.DS_Store`): refuse. Name the folder and what is in it, and ask for another path. Never merge into, overwrite or clean an existing folder.
- **Exists and is a file**: refuse the same way.
- **Exists and is empty**, or **does not exist**: continue. Create missing parent folders only after telling the user which ones.
- **Inside the current code repository** (the vault path is below the repository root): stop and warn that the vault would be committed with the code and may be published. Continue only if the user says yes again.

### 2. Copy the template

Copy every file and folder of `<template>` into `<vault>`, keeping the tree as it is, including the `.gitkeep` files that keep empty folders in git and `99-Meta/Templates/` with its placeholders and comments untouched. Do not copy `.obsidian/` or any other folder that is not in the template. Do not add folders, notes or sections the template does not have, except the concept notes and the PROJECT.md concepts list below.

Use today's date as `YYYY-MM-DD` in every step below.

### 3. Fill PROJECT.md

Edit `<vault>/PROJECT.md`:

- Frontmatter: `name: "<Name>"`, `status: active`, `phase: "<phase>"` (as the user wrote it, same capitalization), `next: "<next step>"`, `created` and `updated` set to today, `repo: "<slug or URL>"` or `repo: ""` when there is none. Keep `type: project`. Quote the `name`, `phase`, `next` and `repo` values.
- Heading: `# <Name>`. Write the name exactly as the user gave it everywhere, including the binding's `projectName`; never lower-case or slugify it.
- `## Purpose`: the confirmed purpose. Remove the HTML comment.
- `## Objectives`: one plain `- ` bullet per confirmed objective, in place of the comment. Never a checkbox: progress lives on milestone work items, which `work-flow` links under `## Milestones`. Leave the `## Milestones` comment as it is.
- `## Non-Goals / Out of Scope`: the confirmed non-goals; remove the whole section when there are none.
- `## Domain Concepts`: add this section after Non-Goals only when Stage 1 kept at least one concept: one line per concept, `- [[<Concept Name>]] — <one-line definition>`. These links are what keep the concept notes from being orphans.
- `## Local Code Repository (Optional)`: if the user wants the vault to point back to a local code checkout, write its path in place of `{{local-repo-path-if-applicable}}` and keep the note line. Otherwise remove the whole section. The vault is private; this path never goes into a public repository.

### 4. Fill NOW.md

Edit `<vault>/NOW.md`:

- Frontmatter `updated`: today.
- `## Project Snapshot`: replace `{{Project Name}}` with the name, the Purpose comment with a 1–2 line summary, and the Current Milestone comment with the phase (no work item exists yet, so no link).
- `## Active Work` and `## Active Non-Negotiable Decisions`: leave the "no items yet" lines as they are. Stage 1 creates no work items or decisions.
- `## Last Session Handoff`: keep the heading and the blockquote, and write `Date` today, `Agent` your agent name (`Claude Code`, `Antigravity`, `Codex` or `Human`), `What changed` "Created the vault with init-vault" plus the number of concept notes, `Next step` the confirmed next step, and `Blockers / Open questions` anything Stage 1 left open, or `None`.

Keep NOW.md under 150 lines.

### 5. Seed the concepts

For each kept concept, write `<vault>/02-Knowledge/<Concept Name>.md` from `<template>/99-Meta/Templates/Concept.md`:

- Frontmatter as in the template, `created` and `updated` today, `related: []` or quoted wikilinks to other seeded concepts (`related: ["[[Other Concept]]"]`).
- `# <Concept Name>`, then Definition, Rules & Boundaries and Examples filled with what the user said. Remove HTML comments. Leave out a bullet the interview gave no content for instead of writing a placeholder, and leave out the whole Rules & Boundaries section when it has no bullets; keep at least the Definition.

The file name is the concept's title as the user says it (it is also the wikilink text). Use no characters that are invalid in file names (`/ \ : * ? " < > |`). Write no other notes: no example work items, decisions, specs or inbox notes.

### 6. Stamp the remaining dates

Replace the frontmatter `updated: YYYY-MM-DD` with today in `<vault>/99-Meta/Vault Conventions.md`, `<vault>/99-Meta/Health View.md` and `<vault>/99-Meta/Health.md`. Change only that frontmatter line; the conventions text uses `YYYY-MM-DD` on purpose. Then search every file outside `99-Meta/Templates/` for leftover `{{` placeholders or a frontmatter date still reading `YYYY-MM-DD`, and fix what you find.

### 7. Offer the repository binding

Do this only when the working directory is inside a git repository (`git rev-parse --show-toplevel` succeeds, or a `.git` folder is at its root). Call that root `<repo>`.

1. If `<repo>/.obsidian-agents.local.json` already exists, do not touch it. Show its `vaultPath` and tell the user to change it by hand if it should point to the new vault.
2. Otherwise ask whether to bind this repository to the new vault. On yes, write `<repo>/.obsidian-agents.local.json` with the shape of `<repo>/.obsidian-agents.example.json` (or, if there is none, the two keys below), the absolute `<vault>` path and a project name:

   ```json
   {
     "vaultPath": "/absolute/path/to/the/new-vault",
     "projectName": "my-project"
   }
   ```

3. Check that `<repo>/.gitignore` lists `.obsidian-agents.local.json`. If it does not, warn that the file would be committed and offer to add the line. The binding holds a private, machine-specific path and must stay out of git.

Outside a git repository, skip this step and say so.

### 8. Check the result

If `skills/maintain-vault/scripts/vault_health.py` exists (from this skill's folder: `../maintain-vault/scripts/vault_health.py`), run:

```bash
python3 skills/maintain-vault/scripts/vault_health.py "<vault>" --json --note
```

This writes `99-Meta/health.json` and regenerates `99-Meta/Health.md`. A fresh vault should report 0 errors and 0 warnings. Fix every finding the steps above caused (a leftover placeholder date, an unlinked concept, an unquoted YAML wikilink) and run it again. If the checker is not available, skip this step and say it was skipped.

### 9. Report

Show the user:

- the vault path and the tree of files written;
- the PROJECT.md frontmatter;
- the concept notes created, or that there were none;
- whether the binding was written, left alone, or skipped;
- the health score, or that the check was skipped;
- the next step: open the folder as a vault in Obsidian, and start each session with `session-sync`.

## Rules

- Nothing is written before the user confirms the Stage 1 summary.
- Never write into a folder that already has contents, and never overwrite an existing file, including `.obsidian-agents.local.json`.
- Seed only what discovery confirmed. No example notes, no empty concept stubs, no extra sections.
- Never put a private local path into a file of a public repository, and never into `repo`.
- Do not rely on `.base` files or the Obsidian CLI.
