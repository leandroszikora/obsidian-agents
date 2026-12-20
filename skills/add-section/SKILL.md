---
name: add-section
description: Adds a new numbered section to an obsidian-agents vault after interviewing the user about its purpose. Creates the folder, registers its note type and status vocabulary in Vault Conventions.md, adds a note template, optionally adds an Obsidian Base, and runs the vault-health checker if present. Refuses a reused folder number or type name. Use when the user says "add a section", "new vault section", "create a new folder for X in the vault", or "the vault needs a place for X".
---

# Add Section

Extends the vault's lean core (`00-Inbox` … `03-Decisions`, `99-Meta`) with one new section only when a real need exists. Uses plain file operations; Obsidian CLI and `.base` rendering are optional.

## 1. Locate the vault

1. Read `vaultPath` from `.obsidian-agents.local.json` in the repository root; valid only if `<vault>/NOW.md` and `<vault>/99-Meta/` exist.
2. Otherwise use the current folder if it has both `NOW.md` and `99-Meta/`.
3. Otherwise ask the user for the path. Never guess, search the disk, or create a vault.

Then read `<vault>/AGENTS.md` and `<vault>/99-Meta/Vault Conventions.md` before changing anything.

## 2. Interview (before creating anything)

Ask a few questions at a time, challenge vague answers, and confirm the result back in one short summary before step 3. Capture:

1. **Purpose**: what does this section hold that `01-Work/`, `02-Knowledge/` or `03-Decisions/` cannot? If an existing section fits, say so and stop.
2. **Note type**: one lowercase kebab-case `type` name for its notes (e.g. `experiment`, `contact`).
3. **Status vocabulary**: 2–6 kebab-case `status` tokens, in lifecycle order. No spaces; nuance goes in the note body.
4. **Properties**: any type-specific frontmatter beyond `type`, `status`, `updated`.
5. **Folder**: a short human name and the next number (see below).
6. **Base**: does the user want a dashboard for it? Default no; offer one only when the section is queried by status or date.

## 3. Refusal checks (hard stops)

Run these on disk before writing; on any hit, refuse, name the clash, and ask for a different value. Never overwrite, renumber or merge.

- **Folder number**: list the top-level folders of `<vault>`. If any already starts with the chosen `NN-` prefix, refuse. Suggest the lowest unused number from `04` to `89`; `00`–`03` and `99` are reserved for the core.
- **Type name**: collect every type already named in `Vault Conventions.md` (the `type:` line in section 2 and the first column of the status table) and every `type:` value in `<vault>/99-Meta/Templates/`. If the chosen name is in either, refuse.
- **Folder name**: refuse if a folder with that exact name exists.

## 4. Create

Do all four edits, then show the user the list of files touched.

1. **Folder**: create `<vault>/NN-Name/`. Keep it empty; no placeholder notes.
2. **Conventions** (`99-Meta/Vault Conventions.md`), changing only these places and leaving every other byte alone:
   - add the type to the `type:` line under "Required on every note";
   - add a row to the `status` vocabulary table: the type and its tokens joined with ` · `;
   - add a row to the folder table: the folder and its role;
   - add any type-specific properties to the optional properties block;
   - set frontmatter `updated` to today (`YYYY-MM-DD`).
3. **Template**: write `<vault>/99-Meta/Templates/<Type Title>.md` with frontmatter `type`, the first status token, `created: YYYY-MM-DD`, `updated: YYYY-MM-DD`, and `related: []` (quote any wikilinks), plus a short body skeleton for the purpose. Follow the shape of the existing templates.
4. **Base** (only if requested): write `<vault>/99-Meta/Bases/<Type Title>.base`, modelled on `Work.base`: filter `type == "<type>"`, exclude `99-Meta/Templates`, one view per status group, sorted by `updated`.
5. **Docs**: if `<vault>/AGENTS.md` has a Folder Map, add one line for the new folder. Do not edit `NOW.md`.

## 5. Verify

1. If the repository has `skills/vault-health/` (or the vault has `99-Meta/` health tooling), run its checker against `<vault>` and report any finding that mentions the new type, folder or template. If it is absent, say it was skipped; it is never required.
2. Confirm: folder exists, the type appears exactly once in the status table, the template's `type` and `status` match the vocabulary, and the number and type are unique.

## Rules

- One section per run. Never rename, move or delete existing folders or notes.
- Ask before adding a section the interview shows is redundant.
- Never write notes into the new folder; creating notes is the user's next step, using the template.
