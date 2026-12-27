---
name: hub-sync
description: Syncs project status from multiple obsidian-agents vaults into a central Hub vault by reading each vault's PROJECT.md frontmatter, optional 99-Meta/obsidian-agents.json mapping, backlog item counts, and 99-Meta/health.json (strictly read-only), validating optional vault layout and code-repo pairing rules, then writing one generated snapshot note per project with an overwrite guard. Use when the user asks to sync the hub, refresh project snapshots, check vault names and folder layout across projects, update the projects board across vaults, or set up cross-vault tracking.
---

# Hub Sync

Collects high-level status from separate project vaults into a single private Hub vault without symlinking vaults together or mixing private/client notes. Uses plain Python 3 (standard library only) and works without Obsidian.

## 1. Locate the Hub vault

1. If the user gave a Hub path, use it.
2. Otherwise, check the current folder for `99-Meta/Vault Registry.md`.
3. Otherwise, ask the user for the Hub vault path. Never guess or search the disk, and never create a Hub vault unasked.

Call it `<hub>`.

## 2. Run the sync script

```bash
python3 skills/hub-sync/scripts/hub_sync.py "<hub>"
```

Use the script path relative to this skill's folder if the working directory is elsewhere. Options:

| Option | Effect |
|---|---|
| `--registry PATH` | Path to the registry note (default: `<hub>/99-Meta/Vault Registry.md`). |
| `--output-dir PATH` | Folder where generated project notes are written (default: `<hub>/Projects`). |
| `--vault-root PATH` | Expected root folder for registered vaults (overrides `vault_root` in registry frontmatter). |
| `--vault-pattern PATTERN` | Expected vault path pattern such as `<root>/<project>/<project>-vault` (overrides `vault_pattern` in registry frontmatter). |
| `--today YYYY-MM-DD` | Date used for the `synced` stamp; for reproducible runs. |
| `--strict` | Exit 1 if any registered vault or code path is missing, fails layout/name/binding checks, has invalid config, lacks `PROJECT.md`, or has unmapped work statuses. |

Exit codes: `0` ok, `1` warnings/issues under `--strict`, `2` bad arguments, missing Hub/registry, or refused overwrite.

## 3. Hub Registry Format (`99-Meta/Vault Registry.md`)

The registry note lists each project vault in a Markdown table and can optionally declare a standard layout in its frontmatter:

```markdown
---
type: reference
status: active
updated: 2026-12-20
vault_root: ~/Projects
vault_pattern: <root>/<project>/<project>-vault
---

# Vault Registry

| Name | Key | Vault Path | Code Path | Project | Remote |
|---|---|---|---|---|---|
| alpha-vault | ALP | `~/Projects/alpha/alpha-vault` | `~/Projects/alpha/alpha-app` | alpha | `example/alpha-app` |
| beta-vault | BET | `~/Projects/beta/beta-vault` | - | beta | `example/beta-vault` |
```

- `Name` (optional): standardized vault folder name (e.g. `alpha-vault`). When set, `hub_sync.py` warns if the actual vault folder name differs from `Name`.
- `Key` (optional): short project key (e.g. `ALP`), copied into the generated snapshot's `key` frontmatter field when present.
- `Vault Path` (or `Path`): local path to the project vault (`~` is expanded; relative paths resolve against `<hub>`). Use `-` or leave empty for rows without a vault.
- `Code Path` (optional): local path to the paired code repository (`~` expanded; relative paths resolve against `<hub>`). Use `-` or leave empty when a project has no separate code repo.
- `Project`: project identifier/slug (used for `<project>` in `vault_pattern` and as a fallback display name if `PROJECT.md` has no `name`).
- `Remote` (optional): repository slug or URL; used as a fallback `repo` value if `PROJECT.md` omits `repo`.
- `Note` (optional): custom filename stem in `Projects/` (defaults to the project's `name`).

### Optional Layout & Pairing Checks

When configured in registry frontmatter (`vault_root`, `vault_pattern`) or via CLI (`--vault-root`, `--vault-pattern`), `hub_sync.py` checks every registered row read-only and warns on:

1. **Outside configured root**: `Vault Path` does not sit inside `vault_root`.
2. **Pattern mismatch**: `Vault Path` does not match `vault_pattern` (supports `<root>`, `<project>`, `<name>`, and `<key>` placeholders, e.g. `<root>/<project>/<project>-vault`).
3. **Folder name mismatch**: the vault directory's basename differs from the row's `Name` column.
4. **Missing vault or code path**: `Vault Path` or `Code Path` does not exist on disk.
5. **Code binding mismatch**: `Code Path` contains `.obsidian-agents.local.json` whose `vaultPath` points to a different directory than the row's `Vault Path`.

Projects that do not have their own vault can live as hand-kept notes in `<hub>/Projects/` (`type: project`, `source: manual`) without the generator marker. Because `hub_sync.py` refuses to overwrite any file lacking `<!-- generated-by: hub-sync -->`, hand-kept project notes are never clobbered.

## 4. Project Vault Contract

Each project vault is opened **strictly read-only**. `hub_sync.py` reads three things:

1. **`PROJECT.md` frontmatter** (hub fields):
   - `name`: project display name
   - `status`: `active` | `paused` | `archived`
   - `phase`: current milestone or phase
   - `next`: short next-step summary
   - `updated`: `YYYY-MM-DD`
   - `repo`: optional repository slug or URL
2. **Backlog items** (default folder `01-Work/`, default `type: work`, default `status` key):
   - Counts items into the canonical work vocabulary: `idea`, `ready`, `in-progress`, `blocked`, `done`, `discarded`.
   - Change folders are counted once because only `proposal.md` carries the work type.
   - Hidden files/folders, symlinks, and `99-Meta/Templates/` are skipped.
3. **`99-Meta/health.json`** (optional, written by `maintain-vault` / `vault_health.py --json`):
   - Reads `score.errors`, `score.warnings`, `score.notes_checked`, and `as_of`.
   - When absent, `health_status` is set to `unknown`.

### Optional Per-Vault Mapping (`99-Meta/obsidian-agents.json`)

Vaults with localized keys or different folder names add `99-Meta/obsidian-agents.json` instead of renaming their existing notes:

```json
{
  "project_note": "PROJECT.md",
  "backlog_folder": "01-Backlog",
  "type_key": "tipo",
  "work_types": ["tarea"],
  "status_key": "estado",
  "status_map": {
    "idea": "idea",
    "listo": "ready",
    "en-progreso": "in-progress",
    "bloqueado": "blocked",
    "hecho": "done",
    "descartado": "discarded"
  },
  "project_fields": {
    "name": "nombre",
    "status": "estado",
    "phase": "fase",
    "next": "siguiente",
    "updated": "actualizado"
  }
}
```

Every key is optional and falls back to the standard `obsidian-agents` defaults. The `maintain-vault` health checker reads the same file, so mapped vaults are audited under their own property names, while the root `NOW.md`, `PROJECT.md` and `README.md` may keep the standard `type`, `status` and `updated`; it also accepts `updated_key` and `created_key` (see that skill).

## 5. Dashboard (`Projects.base`)

Copy [Projects.base](./Projects.base) into `<hub>/99-Meta/Bases/Projects.base` (or `<hub>/Projects.base`) to view all vault-backed and hand-kept projects together in Obsidian Bases, with views for Active, Blocked, Needs Attention, and All Projects.

## 6. Report Results

After running `hub_sync.py`, report:
- How many projects synced and which notes were updated.
- Any warnings (missing vault or code path, vault outside root or layout pattern, folder-name mismatch, `.obsidian-agents.local.json` `vaultPath` mismatch, missing `PROJECT.md`, unmapped statuses, or missing `health.json`).
- If the script refused to overwrite a file without `<!-- generated-by: hub-sync -->`, report the conflicting path and ask the user whether to rename the registry's `Note` column or add the marker. Never overwrite a hand-kept note automatically.
