---
name: maintain-vault
description: Audits an obsidian-agents vault with a read-only checker (broken wikilinks and embeds, missing frontmatter, statuses outside the vocabulary, non-ISO dates, unquoted YAML wikilinks, superseded decisions without a link, NOW.md over 150 lines, backtick note paths, orphans, stale living notes, aging inbox items, literal secrets), reports findings grouped by severity, and fixes them only after the user says yes. Use when the user asks to check, audit, clean, lint, or maintain the vault, asks about vault hygiene or health, or wants the health report refreshed.
---

# Maintain Vault

Reports first, edits only after a yes. A report-only request writes nothing, `99-Meta/Health.md` and `99-Meta/health.json` included: run the checker without `--json` and `--note`, and offer to refresh them afterwards. The checker is plain Python 3 (standard library only) and works without Obsidian, so any agent can run it.

## 1. Locate the vault

Same order as `session-sync`, stopping at the first that works:

1. `vaultPath` from `.obsidian-agents.local.json` in the repository root (valid only if `<vaultPath>/NOW.md` and `<vaultPath>/99-Meta/` exist).
2. The current folder, if it contains `NOW.md` and `99-Meta/`.
3. Otherwise ask the user for the path. Never guess or search the disk, and never create a vault.

Call it `<vault>`.

## 2. Run the checker

For a report-only request, run it without `--json` and `--note`. To refresh the Health files (after fixing, or when the user asks for the health report to be refreshed), use:

```bash
python3 skills/maintain-vault/scripts/vault_health.py "<vault>" --json --note
```

Use the script path relative to this skill's folder if the working directory is elsewhere. Options:

| Option | Effect |
|---|---|
| `--json [PATH]` | Also write the machine-readable report. Without `PATH`, it goes to `<vault>/99-Meta/health.json`. Put the vault argument first. |
| `--note [PATH]` | Also write the generated Health note (score, errors and warnings grouped by check, wikilinks to each note). Without `PATH`, it goes to `<vault>/99-Meta/Health.md`. Refuses to overwrite an existing file that lacks `<!-- generated-by: vault-health -->`; a refused run writes nothing, so a `--json` report requested with it stays as it was too. |
| `--strict` | Exit 1 when there are errors (warnings never fail). Use in hooks and CI. |
| `--today YYYY-MM-DD` | Date used for ages; for reproducible runs. |

The script never edits user notes (only the files requested via `--json` or `--note`). It skips template folders (`99-Meta/Templates/`, the folder set in Obsidian's core Templates plugin in `.obsidian/templates.json`, and `templates_folder` below), generated Health notes, `.obsidian/`, other hidden folders and files, and symlinks. Files and folders listed in the vault's root `.gitignore` (for example a private `Datos/` folder) are never walked or opened, so nothing inside them is read or reported; a pattern with a slash before its end, such as `/Datos/`, matches from the vault root, and one without, such as `*.csv`, matches at any depth. `AGENTS.md` and `CLAUDE.md` are not held to the frontmatter contract; a root `README.md` without frontmatter is exempt too, while one with frontmatter is still checked. Exit codes: 0 ok, 1 errors under `--strict`, 2 bad arguments or refused overwrite.

### Vaults with their own property names

A vault that writes its properties in another language (for example `tipo`, `estado` and `actualizado` instead of `type`, `status` and `updated`) declares them in the optional `99-Meta/obsidian-agents.json`, the same file `hub-sync` reads. The checker uses:

| Key | Effect |
|---|---|
| `type_key`, `status_key`, `updated_key`, `created_key` | The vault's names for `type`, `status`, `updated` and `created`. Without `updated_key`, `project_fields.updated` is used. |
| `work_types` | The vault's type words for work items; they are checked as `work`. |
| `status_map` | The vault's work statuses mapped to the standard ones (for example `"en-progreso": "in-progress"`). |
| `statuses` | Allowed statuses for other types, in the vault's own words; they replace the standard list for that type (for example `"decision": ["vigente", "superado"]`). List them in the standard order of that type's vocabulary, so `session-sync`, `work-flow` and `memory-gardener` can tell which word means `active` and which `superseded`. `hub-sync` does not read it and accepts only work statuses in `status_map`. |
| `stateless_types` | Types that carry no status, in the vault's own words (for example `["concepto", "moc", "snapshot"]`). Notes of these types need no `status`; they still need `type` and `updated`, and a status they do have is still checked. |
| `templates_folder` | A template folder to skip besides `99-Meta/Templates/`, so empty placeholders are not reported (for example `"99-Meta/Plantillas"`). Not needed when Obsidian's Templates plugin already names it. |

The root `NOW.md`, `PROJECT.md` and `README.md` may keep the standard `type`, `status` and `updated` keys, because `hub-sync` reads `PROJECT.md` under them when `project_fields` does not rename them. Each key is looked up on its own: the vault's name wins when the note has it, and the standard name is used otherwise. Values are checked either way, and every other note needs the vault's own names.

Findings name the keys and values the note uses, and a missing field by the vault's own name. If the file is unreadable or a key has the wrong shape, the checker prints a warning on stderr and falls back to the standard names.

## 3. The 12 checks

Errors (the vault contract is broken):

1. `broken-link`: a `[[wikilink]]` or `![[embed]]` that resolves to no note or file. Code spans, code fences and HTML comments are ignored. Table aliases written as `[[note\|alias]]` resolve like `[[note|alias]]`. As in Obsidian, a bare-name link such as `[[D-03]]` also resolves to a note whose frontmatter `aliases` (or legacy `alias`) lists that name, written as a flow list, a block list or a single value; a path link never resolves through an alias. A path link such as `[[local-folder/Note]]` into a file or folder listed in the vault's root `.gitignore` is not reported, since that folder is kept out of git on purpose (negated `!` patterns are not supported). Because the checker never lists ignored folders, a bare-name link such as `[[Note]]` to a note inside one is reported; link it by path instead.
2. `missing-field`: no `type`, `status` or `updated` in the frontmatter (or the vault's mapped names for them; the root `NOW.md`, `PROJECT.md` and `README.md` may use either, and a root `README.md` without frontmatter is exempt). Types listed in the mapping's `stateless_types` need no `status`.
3. `status-vocabulary`: `status` has spaces or is not allowed for the note's `type`. The vocabulary is read from the status table in `99-Meta/Vault Conventions.md` and the mapping's `statuses`; unknown types are not checked. Mapped work statuses are checked after `status_map` translates them.
4. `bad-date`: `created`, `updated`, `date`, `due` or `closed` is not a valid `YYYY-MM-DD`.
5. `unquoted-wikilink`: a wikilink in frontmatter that is not inside quotes.
6. `superseded-without-link`: a `type: decision` with `status: superseded` and no `superseded_by`.
7. `now-too-long`: `NOW.md` has more than 150 lines.
12. `secret`: a literal key, token or password assignment. Output gives only the line and the length, never the value.

Warnings (worth fixing, not breaking):

8. `backtick-path`: a note path in backticks (for example `01-Work/Some Note.md`) that exists in the vault, or a whole `[[wikilink]]` to an existing note in backticks (Obsidian shows it as code, not a link); both should be plain wikilinks. Notes under `99-Meta/` are not scanned, since the conventions quote paths on purpose.
9. `orphan`: a note nothing else links to. Root files, `99-Meta/` and `00-Inbox/` are exempt.
10. `stale-living`: a `concept` or `spec` note, or any note with `nature: living`, not updated for more than 60 days. Snapshots and closed statuses (`archived`, `superseded`, `deprecated`, `done`, `discarded`) are never stale, so notes that are meant to stay still do not flood the list.
11. `inbox-aging`: an item in `00-Inbox/` older than 14 days by `created` (or `updated` when `created` is absent).

## 4. Report, then ask

1. Show the score line (errors, warnings, notes checked), then the findings grouped by check, errors first, with `path:line` and the message.
2. For each group, propose a concrete fix. Examples: quote the YAML wikilink; replace the spaced status with a vocabulary token and move the nuance to the note body; turn a backtick path into a `[[wikilink]]`; add `superseded_by` pointing to the superseding decision; ask the user whether a broken link should be created, retargeted or removed.
3. Ask which groups to fix. **Do not edit anything before the user says yes.** Findings that need judgment (broken links, orphans, stale notes, inbox items, secrets) are asked about one by one.
4. For a secret, do not copy the value anywhere. Tell the user to rotate it and offer to replace it with a reference to where it is kept.
5. Read `<vault>/AGENTS.md` and `<vault>/99-Meta/Vault Conventions.md` before the first edit, and follow them.

## 5. After fixing

Re-run the checker with `--json --note`, so `99-Meta/health.json` and `99-Meta/Health.md` reflect the vault as it is now, and report the new score next to the old one. Mention anything left for the user.

## Optional: pre-commit hook

For vaults kept in git, see [pre-commit-hook.md](./pre-commit-hook.md).

## Rules

- Never edit `99-Meta/Templates/` placeholders to satisfy the checker.
- Never move, delete or rename notes in this skill; hand that to the user or a maintenance agent that asks first.
- Do not rely on `.base` files or the Obsidian CLI.
