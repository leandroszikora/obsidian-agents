#!/usr/bin/env python3
"""Read-only multi-vault sync for an obsidian-agents Hub vault.

Usage: hub_sync.py HUB [--registry PATH] [--output-dir PATH] [--vault-root PATH] [--vault-pattern PATTERN] [--today YYYY-MM-DD] [--strict]

Python 3 standard library only. Opens each registered project vault and code
repository read-only, checks optional layout and pairing rules, and writes one
generated status note per project into the Hub's Projects folder, refusing to
overwrite any existing file that lacks its generator marker.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys

GENERATED_MARKER = "<!-- generated-by: hub-sync -->"
CANONICAL_STATUSES = (
    "idea",
    "ready",
    "in-progress",
    "blocked",
    "done",
    "discarded",
)
OPEN_STATUSES = ("idea", "ready", "in-progress", "blocked")
HUB_FIELDS = ("name", "status", "phase", "next", "updated", "repo")
EMPTY_PATH_TOKENS = {"", "-", "none", "n/a"}


def parse_date(value):
    if value and re.match(r"^\d{4}-\d{2}-\d{2}$", value):
        try:
            return dt.date.fromisoformat(value)
        except ValueError:
            return None
    return None


def parse_scalar(raw):
    text = raw.strip()
    if not text:
        return ""
    if text[0] in ("\"", "'"):
        quote = text[0]
        out = []
        escaped = False
        for ch in text[1:]:
            if quote == "\"" and escaped:
                out.append(ch)
                escaped = False
            elif quote == "\"" and ch == "\\":
                escaped = True
            elif ch == quote:
                return "".join(out)
            else:
                out.append(ch)
        return text[1:]
    return re.sub(r"\s+#.*$", "", text).strip()


def parse_frontmatter(text):
    """Return {key: scalar_str} from YAML frontmatter, or {} if absent."""
    lines = text.splitlines()
    if not lines or lines[0].lstrip("\ufeff").rstrip() != "---":
        return {}
    end = None
    for i in range(1, len(lines)):
        if lines[i].rstrip() in ("---", "..."):
            end = i
            break
    if end is None:
        return {}
    fm = {}
    for i in range(1, end):
        m = re.match(r"^([A-Za-z_][\w-]*)\s*:\s*(.*)$", lines[i])
        if m:
            fm[m.group(1)] = parse_scalar(m.group(2))
    return fm


def yaml_quote(value):
    cleaned = " ".join(str(value).splitlines()).strip()
    escaped = cleaned.replace("\\", "\\\\").replace("\"", "\\\"")
    return '"%s"' % escaped


def sanitize_filename(name):
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "-", name).strip().strip(".")
    return cleaned or "Project"


def strip_markdown_blocks(text):
    """Remove frontmatter, fenced code blocks, and HTML comments."""
    lines = text.splitlines()
    start = 0
    if lines and lines[0].lstrip("\ufeff").rstrip() == "---":
        for i in range(1, len(lines)):
            if lines[i].rstrip() in ("---", "..."):
                start = i + 1
                break
    body = "\n".join(lines[start:])
    body = re.sub(r"^(```|~~~).*?^\1[^\n]*$", "", body, flags=re.S | re.M)
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    return body


def split_table_row(line):
    stripped = line.strip()
    if not stripped.startswith("|"):
        return None
    cells = stripped.strip("|").split("|")
    return [c.strip() for c in cells]


def is_separator_row(cells):
    return all(bool(re.match(r"^:?-{2,}:?$", c.replace(" ", ""))) for c in cells if c or True)


def clean_cell(cell):
    cell = cell.strip()
    if len(cell) >= 2 and cell[0] == "`" and cell[-1] == "`":
        cell = cell[1:-1].strip()
    return cell


def resolve_path(raw_path, base_dir):
    expanded = os.path.expanduser(raw_path)
    if not os.path.isabs(expanded):
        expanded = os.path.join(base_dir, expanded)
    return os.path.normpath(expanded)


def canonical_path(path):
    return os.path.normpath(os.path.realpath(path))


def cell_value(row, idx):
    if idx is None or idx >= len(row):
        return ""
    val = clean_cell(row[idx])
    return "" if val.lower() in EMPTY_PATH_TOKENS else val


def parse_registry(registry_path, hub_root):
    """Read vault entries and optional layout settings from the Hub registry note."""
    with open(registry_path, encoding="utf-8", errors="replace") as fh:
        raw_text = fh.read()

    fm = parse_frontmatter(raw_text)
    raw_root = (fm.get("vault_root") or fm.get("layout_root") or "").strip()
    raw_pattern = (fm.get("vault_pattern") or fm.get("layout_pattern") or "").strip()
    layout = {
        "vault_root": resolve_path(raw_root, hub_root) if raw_root.lower() not in EMPTY_PATH_TOKENS else None,
        "vault_pattern": raw_pattern if raw_pattern.lower() not in EMPTY_PATH_TOKENS else None,
    }

    body = strip_markdown_blocks(raw_text)
    entries = []
    lines = body.splitlines()
    i = 0
    while i < len(lines):
        header = split_table_row(lines[i])
        if header and i + 1 < len(lines):
            sep = split_table_row(lines[i + 1])
            if sep and len(sep) == len(header) and is_separator_row(sep):
                cols = [c.lower().strip() for c in header]
                name_idx = next(
                    (idx for idx, c in enumerate(cols) if c in ("name", "vault name", "vault_name")),
                    None,
                )
                key_idx = next(
                    (idx for idx, c in enumerate(cols) if c == "key"),
                    None,
                )
                path_idx = next(
                    (idx for idx, c in enumerate(cols) if c in ("vault path", "vault_path", "vault", "path")),
                    None,
                )
                code_idx = next(
                    (idx for idx, c in enumerate(cols) if c in ("code path", "code_path", "code")),
                    None,
                )
                project_idx = next(
                    (idx for idx, c in enumerate(cols) if c == "project"),
                    None,
                )
                remote_idx = next(
                    (idx for idx, c in enumerate(cols) if c == "remote"),
                    None,
                )
                note_idx = next(
                    (idx for idx, c in enumerate(cols) if c in ("note", "file", "output")),
                    None,
                )
                i += 2
                if path_idx is not None or code_idx is not None:
                    while i < len(lines):
                        row = split_table_row(lines[i])
                        if not row:
                            break
                        raw_vault = cell_value(row, path_idx)
                        raw_code = cell_value(row, code_idx)
                        if raw_vault or raw_code:
                            entries.append({
                                "name": cell_value(row, name_idx),
                                "key": cell_value(row, key_idx),
                                "vault_path": resolve_path(raw_vault, hub_root) if raw_vault else "",
                                "code_path": resolve_path(raw_code, hub_root) if raw_code else "",
                                "project": cell_value(row, project_idx),
                                "remote": cell_value(row, remote_idx),
                                "note": cell_value(row, note_idx),
                            })
                        i += 1
                    continue
        i += 1
    return entries, layout


def expand_layout_pattern(pattern, entry, vault_root, hub_root):
    values = {
        "root": vault_root or "",
        "project": entry["project"] or "",
        "name": entry["name"] or "",
        "key": entry["key"] or "",
    }
    placeholders = re.findall(r"<([a-zA-Z_]+)>", pattern)
    result = pattern
    for token in placeholders:
        key = token.lower()
        if key not in values:
            return None, "unsupported placeholder '<%s>' in layout pattern '%s'" % (token, pattern)
        if not values[key]:
            if key == "root":
                return None, "layout pattern '%s' requires vault_root to be configured" % pattern
            return None, "row is missing '%s' required by layout pattern '%s'" % (key, pattern)
        result = result.replace("<%s>" % token, values[key])
    return resolve_path(result, hub_root), None


def check_code_binding(code_path, vault_path):
    binding_path = os.path.join(code_path, ".obsidian-agents.local.json")
    if not os.path.lexists(binding_path):
        return []
    if os.path.islink(binding_path) or os.path.isdir(binding_path):
        return [".obsidian-agents.local.json in %s is not a regular file" % code_path]
    try:
        with open(binding_path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError) as exc:
        return ["invalid .obsidian-agents.local.json in %s: %s" % (code_path, exc)]
    if not isinstance(data, dict):
        return [".obsidian-agents.local.json in %s must be a JSON object" % code_path]
    raw_bound = data.get("vaultPath")
    if not isinstance(raw_bound, str) or not raw_bound.strip():
        return [".obsidian-agents.local.json in %s is missing vaultPath" % code_path]
    bound_path = resolve_path(raw_bound.strip(), code_path)
    if not vault_path:
        return [
            "code repo .obsidian-agents.local.json vaultPath '%s' has no registered vault path"
            % bound_path
        ]
    if canonical_path(bound_path) != canonical_path(vault_path):
        return [
            "code repo .obsidian-agents.local.json vaultPath '%s' differs from registered vault path '%s'"
            % (bound_path, vault_path)
        ]
    return []


def validate_entry_layout(entry, layout, hub_root):
    """Check vault root/pattern, folder-to-registry name, code path, and local binding."""
    issues = []
    vault_path = entry["vault_path"]
    code_path = entry["code_path"]
    registry_name = entry["name"]
    vault_root = layout.get("vault_root")
    vault_pattern = layout.get("vault_pattern")

    if vault_path:
        vault_canon = canonical_path(vault_path)
        outside_root = False
        if vault_root:
            root_canon = canonical_path(vault_root)
            try:
                in_root = os.path.commonpath([root_canon, vault_canon]) == root_canon and vault_canon != root_canon
            except ValueError:
                in_root = False
            if not in_root:
                outside_root = True
                issues.append(
                    "vault path '%s' is outside configured root '%s'" % (vault_path, vault_root)
                )

        if vault_pattern and not outside_root:
            expected, pattern_err = expand_layout_pattern(vault_pattern, entry, vault_root, hub_root)
            if pattern_err:
                issues.append(pattern_err)
            elif canonical_path(expected) != vault_canon:
                issues.append(
                    "vault path '%s' does not match layout pattern '%s' (expected '%s')"
                    % (vault_path, vault_pattern, expected)
                )

        if registry_name:
            folder_name = os.path.basename(os.path.normpath(vault_path))
            if folder_name != registry_name:
                issues.append(
                    "vault folder name '%s' differs from registry name '%s'"
                    % (folder_name, registry_name)
                )

    if code_path:
        if not os.path.isdir(code_path):
            issues.append("code directory not found: %s" % code_path)
        else:
            issues.extend(check_code_binding(code_path, vault_path))

    return issues


def load_vault_config(vault_root):
    """Load optional 99-Meta/obsidian-agents.json, merging with defaults."""
    config = {
        "project_note": "PROJECT.md",
        "backlog_folder": "01-Work",
        "type_key": "type",
        "work_types": {"work"},
        "status_key": "status",
        "status_map": {s: s for s in CANONICAL_STATUSES},
        "project_fields": {},
    }
    path = os.path.join(vault_root, "99-Meta", "obsidian-agents.json")
    if not os.path.lexists(path):
        return config, None
    if os.path.islink(path) or os.path.isdir(path):
        return config, "99-Meta/obsidian-agents.json is not a regular file"
    try:
        with open(path, encoding="utf-8") as fh:
            raw = json.load(fh)
    except (OSError, json.JSONDecodeError) as exc:
        return config, "invalid 99-Meta/obsidian-agents.json: %s" % exc
    if not isinstance(raw, dict):
        return config, "99-Meta/obsidian-agents.json must be a JSON object"

    for key in ("project_note", "backlog_folder", "type_key", "status_key"):
        val = raw.get(key)
        if val is not None:
            if not isinstance(val, str) or not val.strip():
                return config, "config key '%s' must be a non-empty string" % key
            config[key] = val.strip()

    if "work_types" in raw:
        wt = raw["work_types"]
        if not isinstance(wt, list) or not wt or not all(isinstance(x, str) and x.strip() for x in wt):
            return config, "config key 'work_types' must be a non-empty list of strings"
        config["work_types"] = {x.strip().lower() for x in wt}
    elif "work_type" in raw:
        wt = raw["work_type"]
        if not isinstance(wt, str) or not wt.strip():
            return config, "config key 'work_type' must be a non-empty string"
        config["work_types"] = {wt.strip().lower()}

    if "status_map" in raw:
        smap = raw["status_map"]
        if not isinstance(smap, dict):
            return config, "config key 'status_map' must be an object"
        merged = dict(config["status_map"])
        for local_status, canonical in smap.items():
            if not isinstance(local_status, str) or not isinstance(canonical, str):
                return config, "status_map entries must map strings to strings"
            target = canonical.strip().lower()
            if target not in CANONICAL_STATUSES:
                return config, "status_map target '%s' is not in canonical vocabulary" % canonical
            merged[local_status.strip().lower()] = target
        config["status_map"] = merged

    if "project_fields" in raw:
        pfields = raw["project_fields"]
        if not isinstance(pfields, dict):
            return config, "config key 'project_fields' must be an object"
        cleaned = {}
        for canonical, local_key in pfields.items():
            if canonical in HUB_FIELDS and isinstance(local_key, str) and local_key.strip():
                cleaned[canonical] = local_key.strip()
        config["project_fields"] = cleaned

    return config, None


def read_health_json(vault_root):
    path = os.path.join(vault_root, "99-Meta", "health.json")
    if not os.path.lexists(path) or os.path.islink(path) or os.path.isdir(path):
        return None, None
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError) as exc:
        return None, "invalid 99-Meta/health.json: %s" % exc
    score = data.get("score") if isinstance(data, dict) else None
    if not isinstance(score, dict):
        return None, "99-Meta/health.json missing score object"
    errors = int(score.get("errors", 0))
    warnings = int(score.get("warnings", 0))
    notes_checked = int(score.get("notes_checked", 0))
    as_of = str(data.get("as_of") or "")
    if errors > 0:
        status = "errors"
    elif warnings > 0:
        status = "warnings"
    else:
        status = "ok"
    return {
        "status": status,
        "errors": errors,
        "warnings": warnings,
        "notes_checked": notes_checked,
        "as_of": as_of,
    }, None


def count_backlog(vault_root, config):
    counts = {s: 0 for s in CANONICAL_STATUSES}
    unmapped = []
    backlog_root = os.path.join(vault_root, config["backlog_folder"])
    if not os.path.isdir(backlog_root) or os.path.islink(backlog_root):
        return counts, unmapped

    type_key = config["type_key"]
    work_types = config["work_types"]
    status_key = config["status_key"]
    status_map = config["status_map"]

    for dirpath, dirnames, filenames in os.walk(backlog_root, followlinks=False):
        dirnames[:] = sorted(
            d for d in dirnames
            if not d.startswith(".") and not os.path.islink(os.path.join(dirpath, d))
        )
        for fname in sorted(filenames):
            if fname.startswith(".") or not fname.lower().endswith(".md"):
                continue
            full = os.path.join(dirpath, fname)
            if os.path.islink(full):
                continue
            rel = os.path.relpath(full, vault_root).replace(os.sep, "/")
            if rel.startswith("99-Meta/Templates/"):
                continue
            with open(full, encoding="utf-8", errors="replace") as fh:
                fm = parse_frontmatter(fh.read())
            note_type = (fm.get(type_key) or "").strip().lower()
            if note_type not in work_types:
                continue
            raw_status = (fm.get(status_key) or "").strip().lower()
            mapped = status_map.get(raw_status)
            if mapped in counts:
                counts[mapped] += 1
            else:
                unmapped.append((rel, raw_status or "(missing)"))
    return counts, unmapped


def read_project_vault(entry, today):
    vault_root = entry["vault_path"]
    issues = []
    if not os.path.isdir(vault_root):
        return None, ["vault directory not found: %s" % vault_root]

    config, cfg_err = load_vault_config(vault_root)
    if cfg_err:
        issues.append(cfg_err)

    project_path = os.path.join(vault_root, config["project_note"])
    fm = {}
    if os.path.isfile(project_path) and not os.path.islink(project_path):
        with open(project_path, encoding="utf-8", errors="replace") as fh:
            fm = parse_frontmatter(fh.read())
    else:
        issues.append("project note not found: %s" % config["project_note"])

    def hub_field(canonical):
        local_key = config["project_fields"].get(canonical)
        if local_key and local_key in fm and fm[local_key]:
            return fm[local_key]
        return fm.get(canonical, "")

    fallback_name = entry["project"] or entry["name"] or os.path.basename(os.path.normpath(vault_root))
    name = hub_field("name") or fallback_name
    status = hub_field("status") or "active"
    phase = hub_field("phase")
    next_step = hub_field("next")
    updated = hub_field("updated") or today.isoformat()
    repo = hub_field("repo") or entry["remote"]

    counts, unmapped = count_backlog(vault_root, config)
    for rel, raw_status in unmapped:
        issues.append("unmapped status '%s' in %s" % (raw_status, rel))

    health, health_err = read_health_json(vault_root)
    if health_err:
        issues.append(health_err)

    note_stem = sanitize_filename(entry["note"] or name)
    open_items = sum(counts[s] for s in OPEN_STATUSES)
    total_items = sum(counts.values()) + len(unmapped)

    return {
        "note_stem": note_stem,
        "name": name,
        "key": entry["key"],
        "status": status,
        "phase": phase,
        "next": next_step,
        "updated": updated,
        "repo": repo,
        "synced": today.isoformat(),
        "counts": counts,
        "open_items": open_items,
        "total_items": total_items,
        "unmapped": unmapped,
        "health": health,
    }, issues


def has_generator_marker(text):
    return any(line.strip() == GENERATED_MARKER for line in text.splitlines())


def format_project_note(data):
    counts = data["counts"]
    health = data["health"]
    out = [
        "---",
        "type: project",
        "nature: snapshot",
        "source: vault",
        "name: %s" % yaml_quote(data["name"]),
    ]
    if data.get("key"):
        out.append("key: %s" % yaml_quote(data["key"]))
    out.extend([
        "status: %s" % data["status"],
        "phase: %s" % yaml_quote(data["phase"]),
        "next: %s" % yaml_quote(data["next"]),
        "updated: %s" % data["updated"],
        "repo: %s" % yaml_quote(data["repo"]),
        "synced: %s" % data["synced"],
        "open_items: %d" % data["open_items"],
        "idea: %d" % counts["idea"],
        "ready: %d" % counts["ready"],
        "in_progress: %d" % counts["in-progress"],
        "blocked: %d" % counts["blocked"],
        "done: %d" % counts["done"],
        "discarded: %d" % counts["discarded"],
    ])
    if data["unmapped"]:
        out.append("unmapped_items: %d" % len(data["unmapped"]))
    if health is not None:
        out.extend([
            "health_status: %s" % health["status"],
            "health_errors: %d" % health["errors"],
            "health_warnings: %d" % health["warnings"],
            "health_notes: %d" % health["notes_checked"],
        ])
        if health["as_of"]:
            out.append("health_as_of: %s" % health["as_of"])
    else:
        out.append("health_status: unknown")

    out.extend([
        "---",
        "",
        GENERATED_MARKER,
        "",
        "# %s" % data["name"],
        "",
        "> Generated by `hub_sync.py` on `%s`. Do not edit by hand; re-run `hub-sync` to refresh."
        % data["synced"],
        "",
        "## Summary",
        "",
        "| Field | Value |",
        "|---|---|",
        "| Status | `%s` |" % data["status"],
        "| Phase | %s |" % (data["phase"] or "—"),
        "| Next | %s |" % (data["next"] or "—"),
        "| Repo | %s |" % (data["repo"] or "—"),
        "| Updated | `%s` |" % data["updated"],
        "",
        "## Backlog",
        "",
        "| Status | Count |",
        "|---|---:|",
        "| Idea | %d |" % counts["idea"],
        "| Ready | %d |" % counts["ready"],
        "| In Progress | %d |" % counts["in-progress"],
        "| Blocked | %d |" % counts["blocked"],
        "| Done | %d |" % counts["done"],
        "| Discarded | %d |" % counts["discarded"],
        "| **Open total** | **%d** |" % data["open_items"],
    ])
    if data["unmapped"]:
        out.append("| Unmapped | %d |" % len(data["unmapped"]))

    out.extend(["", "## Vault Health", ""])
    if health is not None:
        out.extend([
            "| Metric | Value |",
            "|---|---:|",
            "| Status | `%s` |" % health["status"],
            "| Errors | %d |" % health["errors"],
            "| Warnings | %d |" % health["warnings"],
            "| Notes checked | %d |" % health["notes_checked"],
            "| As of | `%s` |" % (health["as_of"] or "—"),
        ])
    else:
        out.append("No `99-Meta/health.json` found in this vault. Run `maintain-vault` with `--json` to generate it.")
    out.append("")
    return "\n".join(out)


def write_project_note(target, data):
    if os.path.lexists(target):
        if os.path.isdir(target) or os.path.islink(target):
            return False
        with open(target, encoding="utf-8", errors="replace") as fh:
            existing = fh.read()
        if not has_generator_marker(existing):
            return False
    os.makedirs(os.path.dirname(os.path.abspath(target)), exist_ok=True)
    with open(target, "w", encoding="utf-8") as fh:
        fh.write(format_project_note(data))
    return True


def main(argv=None):
    parser = argparse.ArgumentParser(description="Sync project vaults into an obsidian-agents Hub.")
    parser.add_argument("hub", help="path to the Hub vault root")
    parser.add_argument("--registry", default=None, metavar="PATH",
                        help="registry note path (default: <hub>/99-Meta/Vault Registry.md)")
    parser.add_argument("--output-dir", default=None, metavar="PATH",
                        help="output folder for generated notes (default: <hub>/Projects)")
    parser.add_argument("--vault-root", default=None, metavar="PATH",
                        help="expected root directory for registered vaults (overrides registry frontmatter)")
    parser.add_argument("--vault-pattern", default=None, metavar="PATTERN",
                        help="expected vault path pattern, e.g. <root>/<project>/<project>-vault (overrides registry frontmatter)")
    parser.add_argument("--today", metavar="YYYY-MM-DD", help="date used for synced stamp (default: today)")
    parser.add_argument("--strict", action="store_true",
                        help="exit 1 when any registered vault has warnings, layout issues, or unmapped statuses")
    args = parser.parse_args(argv)

    hub_root = os.path.abspath(args.hub)
    if not os.path.isdir(hub_root):
        print("error: %s is not a directory" % args.hub, file=sys.stderr)
        return 2

    today = dt.date.today()
    if args.today:
        today = parse_date(args.today)
        if today is None:
            print("error: --today must be YYYY-MM-DD", file=sys.stderr)
            return 2

    registry_path = os.path.abspath(args.registry) if args.registry else os.path.join(hub_root, "99-Meta", "Vault Registry.md")
    if not os.path.isfile(registry_path):
        print("error: registry note not found: %s" % registry_path, file=sys.stderr)
        return 2

    output_dir = os.path.abspath(args.output_dir) if args.output_dir else os.path.join(hub_root, "Projects")
    entries, layout = parse_registry(registry_path, hub_root)
    if args.vault_root:
        layout["vault_root"] = resolve_path(args.vault_root, hub_root)
    if args.vault_pattern:
        layout["vault_pattern"] = args.vault_pattern.strip()

    synced = 0
    total_issues = 0
    for entry in entries:
        label = entry["project"] or entry["name"] or entry["vault_path"] or entry["code_path"]
        layout_issues = validate_entry_layout(entry, layout, hub_root)
        if entry["vault_path"]:
            data, vault_issues = read_project_vault(entry, today)
            issues = layout_issues + vault_issues
        else:
            data = None
            issues = layout_issues
        for issue in issues:
            total_issues += 1
            print("warning [%s]: %s" % (label, issue), file=sys.stderr)
        if data is None:
            continue
        target = os.path.join(output_dir, "%s.md" % data["note_stem"])
        if not write_project_note(target, data):
            print("error: refusing to overwrite %s without generator marker %s"
                  % (target, GENERATED_MARKER), file=sys.stderr)
            return 2
        synced += 1
        health_label = data["health"]["status"] if data["health"] else "unknown"
        print("synced %s -> %s (open=%d, blocked=%d, health=%s)" % (
            data["name"],
            os.path.relpath(target, hub_root).replace(os.sep, "/"),
            data["open_items"],
            data["counts"]["blocked"],
            health_label,
        ))

    print("Hub sync complete: %d synced, %d warnings" % (synced, total_issues))
    if args.strict and total_issues > 0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
