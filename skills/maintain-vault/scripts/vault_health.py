#!/usr/bin/env python3
"""Health checker for an obsidian-agents vault.

Usage: vault_health.py VAULT [--json [PATH]] [--note [PATH]] [--strict] [--today YYYY-MM-DD]

A vault with localized property names describes them in the optional
99-Meta/obsidian-agents.json mapping (type_key, status_key, updated_key,
created_key, work_types, status_map), the same file hub-sync reads, plus three
keys only this checker reads: statuses (each type's allowed statuses in the
vault's own words), stateless_types (types that carry no status) and
templates_folder. The folder set in Obsidian's core Templates plugin
(.obsidian/templates.json) is skipped as well. The root NOW.md, PROJECT.md and
README.md may keep the standard type, status and updated keys; a root README.md
without frontmatter is exempt from the frontmatter contract, while one with
frontmatter is still checked.

Files and folders the vault's root .gitignore lists are never walked or read:
they are often private material kept out of git, such as bank exports.

Python 3 standard library only. Read-only by default; the only files it can
write are the JSON report requested with --json and the generated Health note
requested with --note. If the note's file exists without the checker's marker,
the run refuses it and writes neither file.
"""
from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import json
import os
import re
import sys

STALE_DAYS = 60
INBOX_DAYS = 14
NOW_MAX_LINES = 150
REQUIRED = ("type", "status", "updated")
DATE_KEYS = ("created", "updated", "date", "due", "closed")
# `date: YYYY-MM-DD` is the literal placeholder shipped in templates and
# NOW.md; flagging it would make the template itself fail.
PLACEHOLDER_DATE = "YYYY-MM-DD"
DEFAULT_VOCAB = {
    "work": {"idea", "ready", "in-progress", "blocked", "done", "discarded"},
    "concept": {"active", "draft", "deprecated"},
    "spec": {"active", "draft", "superseded"},
    "decision": {"active", "superseded"},
    "project": {"active", "archived"},
    "state": {"active", "archived"},
    "reference": {"active", "archived"},
}
STALE_TYPES = {"concept", "spec"}
# Statuses that mean a note is closed, so age no longer matters.
CLOSED_STATUSES = {"archived", "superseded", "deprecated", "done", "discarded"}
CHECKS = (
    ("broken-link", "error"),
    ("missing-field", "error"),
    ("status-vocabulary", "error"),
    ("bad-date", "error"),
    ("unquoted-wikilink", "error"),
    ("superseded-without-link", "error"),
    ("now-too-long", "error"),
    ("backtick-path", "warning"),
    ("orphan", "warning"),
    ("stale-living", "warning"),
    ("inbox-aging", "warning"),
    ("secret", "error"),
)
SEVERITY = dict(CHECKS)
# Files that describe the vault to agents; they carry no frontmatter contract.
NON_NOTE_NAMES = {"agents.md", "claude.md"}
# A root README.md is often a repository's GitHub page rather than a vault note,
# so frontmatter is optional there; if present, it is still checked.
OPTIONAL_FRONTMATTER_NOTES = {"readme.md"}
ORPHAN_EXEMPT_NAMES = {"now.md", "project.md"} | NON_NOTE_NAMES
# hub-sync reads PROJECT.md under the standard keys unless project_fields
# renames them, so a mapped vault may keep those keys on its root notes.
STANDARD_KEY_NOTES = {"now.md", "project.md", "readme.md"}
GENERATED_MARKER = "<!-- generated-by: vault-health -->"
CONFIG_REL = "99-Meta/obsidian-agents.json"
TEMPLATES_REL = "99-Meta/Templates"
OBSIDIAN_TEMPLATES_REL = ".obsidian/templates.json"

WIKILINK = re.compile(r"(!?)\[\[([^\[\]\n]+?)\]\]")
INLINE_CODE = re.compile(r"(`+)(.+?)\1", re.S)
SECRET_PREFIXES = re.compile(
    r"sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{30,}|AKIA[0-9A-Z]{16}"
    r"|AIza[0-9A-Za-z_-]{35}|xox[baprs]-[A-Za-z0-9-]{10,}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----"
)
SECRET_ASSIGNMENT = re.compile(
    r"\b(?:api[_-]?key|secret|password|passwd|token|private[_-]?key)\b"
    r"[\"']?\s*[:=]\s*[\"']?([^\s\"']{8,})",
    re.I,
)
PLACEHOLDER_VALUE = re.compile(r"^(\[\[|<|\{\{|\.\.\.|your[_-]|x{4,}|\*{4,})", re.I)


class Mapping:
    """A vault's own property names and values, mapped to the standard ones."""

    def __init__(self, keys=None, work_types=None, status_map=None, statuses=None,
                 templates_folder=None, stateless_types=None):
        self.keys = {k: k for k in ("type", "status", "updated", "created")}
        self.keys.update(keys or {})
        self.work_types = work_types or {"work"}
        self.status_map = status_map or {}
        self.statuses = statuses or {}
        self.templates_folder = templates_folder
        self.stateless_types = stateless_types or set()


def load_mapping(root):
    """Read the optional 99-Meta/obsidian-agents.json; return (Mapping, problem)."""
    path = os.path.join(root, *CONFIG_REL.split("/"))
    if not os.path.lexists(path):
        return Mapping(), None
    if os.path.islink(path) or not os.path.isfile(path):
        return Mapping(), "%s is not a regular file" % CONFIG_REL
    try:
        with open(path, encoding="utf-8") as fh:
            raw = json.load(fh)
    except (OSError, ValueError) as exc:
        return Mapping(), "invalid %s: %s" % (CONFIG_REL, exc)
    if not isinstance(raw, dict):
        return Mapping(), "%s must be a JSON object" % CONFIG_REL

    def text(value):
        return value.strip() if isinstance(value, str) and value.strip() else None

    keys = {}
    fields = raw.get("project_fields") if isinstance(raw.get("project_fields"), dict) else {}
    # Configs written for hub-sync name the date key only under project_fields;
    # a vault uses one word for it everywhere, so it stands in for updated_key.
    if text(fields.get("updated")):
        keys["updated"] = text(fields["updated"])
    for canonical in ("type", "status", "updated", "created"):
        name = canonical + "_key"
        if name in raw:
            if not text(raw[name]):
                return Mapping(), "%s key '%s' must be a non-empty string" % (CONFIG_REL, name)
            keys[canonical] = text(raw[name])

    work_types = None
    listed = raw.get("work_types", [raw["work_type"]] if "work_type" in raw else None)
    if listed is not None:
        if not isinstance(listed, list) or not listed or not all(text(x) for x in listed):
            return Mapping(), "%s key 'work_types' must be a non-empty list of strings" % CONFIG_REL
        work_types = {text(x).lower() for x in listed}

    status_map = {}
    if "status_map" in raw:
        smap = raw["status_map"]
        if not isinstance(smap, dict) or not all(
                text(k) and text(v) for k, v in smap.items()):
            return Mapping(), "%s key 'status_map' must map strings to strings" % CONFIG_REL
        status_map = {text(k).lower(): text(v).lower() for k, v in smap.items()}

    # hub-sync only accepts work statuses in status_map, so the statuses of
    # other types (a decision's "vigente") need a key of their own.
    statuses = {}
    if "statuses" in raw:
        table = raw["statuses"]
        if not isinstance(table, dict) or not all(
                text(t) and isinstance(v, list) and v and all(text(s) for s in v)
                for t, v in table.items()):
            return Mapping(), ("%s key 'statuses' must map each type to a non-empty "
                               "list of strings" % CONFIG_REL)
        statuses = {text(t): {text(s) for s in v} for t, v in table.items()}

    stateless_types = set()
    if "stateless_types" in raw:
        listed = raw["stateless_types"]
        if not isinstance(listed, list) or not listed or not all(text(x) for x in listed):
            return Mapping(), ("%s key 'stateless_types' must be a non-empty list of "
                               "strings" % CONFIG_REL)
        stateless_types = {text(x).lower() for x in listed}

    templates_folder = None
    if "templates_folder" in raw:
        templates_folder = folder_prefix(raw["templates_folder"])
        if templates_folder is None:
            return Mapping(), ("%s key 'templates_folder' must name a folder inside "
                               "the vault" % CONFIG_REL)
    return Mapping(keys, work_types, status_map, statuses, templates_folder,
                   stateless_types), None


def folder_prefix(value):
    """A vault-relative folder as 'a/b/', or None when it names no subfolder."""
    if not isinstance(value, str):
        return None
    parts = [p for p in value.replace("\\", "/").split("/") if p and p != "."]
    if not parts or ".." in parts:
        return None
    return "/".join(parts) + "/"


def obsidian_templates_folder(root):
    """The folder Obsidian's core Templates plugin uses, if one is set."""
    try:
        with open(os.path.join(root, *OBSIDIAN_TEMPLATES_REL.split("/")),
                  encoding="utf-8") as fh:
            raw = json.load(fh)
    except (OSError, ValueError):
        return None
    return folder_prefix(raw.get("folder")) if isinstance(raw, dict) else None


class Note:
    def __init__(self, rel, text, mapping=None):
        self.rel = rel
        self.text = text
        self.lines = text.splitlines()
        self.raw_fm, self.fm_lines, self.body_start = parse_frontmatter(self.lines)
        self.mapping = mapping or Mapping()
        self.keys = self.property_names()
        self.fm = self.canonical_frontmatter()

    def property_names(self):
        """The name this note uses for each standard key."""
        keys = dict(self.mapping.keys)
        if self.rel.lower() in STANDARD_KEY_NOTES:
            for canonical in REQUIRED:
                if keys[canonical] not in self.raw_fm and canonical in self.raw_fm:
                    keys[canonical] = canonical
        return keys

    def key(self, canonical):
        return self.keys.get(canonical, canonical)

    def canonical_frontmatter(self):
        """Frontmatter under standard keys, with work types and statuses mapped."""
        fm = dict(self.raw_fm)
        for canonical, local in self.keys.items():
            if local != canonical:
                fm.pop(canonical, None)
                if local in self.raw_fm:
                    fm[canonical] = self.raw_fm[local]
        ntype = fm.get("type")
        if ntype and ntype[0].lower() in self.mapping.work_types:
            fm["type"] = ("work",) + ntype[1:]
            status = fm.get("status")
            if status and status[0].lower() in self.mapping.status_map:
                fm["status"] = (self.mapping.status_map[status[0].lower()],) + status[1:]
        return fm

    def raw(self, canonical):
        """The value as written in the note, under the key the note uses."""
        entry = self.raw_fm.get(self.key(canonical))
        return entry[0] if entry else None

    @property
    def name(self):
        return os.path.basename(self.rel)

    @property
    def stem(self):
        return os.path.splitext(self.name)[0]

    def get(self, key):
        entry = self.fm.get(key)
        return entry[0] if entry else None

    def aliases(self):
        """Names from `aliases` (or the legacy `alias`) that [[links]] resolve to.

        Obsidian reads these keys under their English names in every vault, so
        the mapping never renames them. Accepts a flow list, a block list or a
        single scalar.
        """
        names = []
        for key in ("aliases", "alias"):
            entry = self.raw_fm.get(key)
            if not entry:
                continue
            value, line_no, has_children = entry
            if value.startswith("[") and value.endswith("]"):
                names += value[1:-1].split(",")
            elif value:
                names.append(value)
            if has_children:
                for i in range(line_no, len(self.lines)):
                    m = re.match(r"^\s*-\s+(.*)$", self.lines[i])
                    if m:
                        names.append(m.group(1))
                    elif self.lines[i].strip() and not self.lines[i][0].isspace():
                        break
        out = []
        for name in names:
            name = re.sub(r"\s+#.*$", "", name).strip()
            if len(name) >= 2 and name[0] == name[-1] and name[0] in "\"'":
                name = name[1:-1].strip()
            if name:
                out.append(name)
        return out


def parse_frontmatter(lines):
    """Return ({key: (scalar, line_no, has_children)}, raw lines, body start)."""
    if not lines or lines[0].lstrip("﻿").rstrip() != "---":
        return {}, [], 0
    end = None
    for i in range(1, len(lines)):
        if lines[i].rstrip() in ("---", "..."):
            end = i
            break
    if end is None:
        return {}, [], 0
    fm = {}
    last = None
    for i in range(1, end):
        line = lines[i]
        m = re.match(r"^([A-Za-z_][\w-]*)\s*:\s*(.*)$", line)
        if m:
            value = re.sub(r"\s+#.*$", "", m.group(2)).strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            last = m.group(1)
            fm[last] = [value, i + 1, False]
        elif last and line.strip():
            fm[last][2] = True
    return {k: tuple(v) for k, v in fm.items()}, list(enumerate(lines[1:end], 2)), end + 1


def mask_code(text, inline=True):
    """Blank out code and comments, keeping newlines so line numbers hold.

    With inline=False, inline code spans stay visible so they can be inspected.
    """

    def blank(m):
        return re.sub(r"[^\n]", " ", m.group(0))

    text = re.sub(r"^(```|~~~).*?^\1[^\n]*$", blank, text, flags=re.S | re.M)
    text = re.sub(r"<!--.*?-->", blank, text, flags=re.S)
    return INLINE_CODE.sub(blank, text) if inline else text


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def walk(root, skipped=(TEMPLATES_REL + "/",), ignored=()):
    """Yield (relpath, is_checked) for visible files; skip symlinks and hidden.

    Files under a skipped folder prefix (templates) are listed so links to them
    resolve, but are not checked. Gitignored files and folders are not listed
    at all, so nothing inside them is ever opened.
    """
    skipped = tuple(p.lower() for p in skipped)
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        base = os.path.relpath(dirpath, root).replace(os.sep, "/")
        base = "" if base == "." else base + "/"
        dirnames[:] = sorted(
            d for d in dirnames
            if not d.startswith(".") and not os.path.islink(os.path.join(dirpath, d))
            and not ignored_path(base + d, ignored, is_dir=True)
        )
        for fname in sorted(filenames):
            full = os.path.join(dirpath, fname)
            if fname.startswith(".") or os.path.islink(full):
                continue
            rel = base + fname
            if ignored_path(rel, ignored, is_dir=False):
                continue
            yield rel, not rel.lower().startswith(skipped)


def load_vocab(root, mapping=None):
    """Read the status table from Vault Conventions.md; defaults fill gaps.

    A type listed under the mapping's statuses takes those statuses instead.
    """
    vocab = {k: set(v) for k, v in DEFAULT_VOCAB.items()}
    path = os.path.join(root, "99-Meta", "Vault Conventions.md")
    try:
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
    except OSError:
        lines = []
    in_table = False
    for line in lines:
        if "Controlled" in line and "status" in line and line.lstrip().startswith("#"):
            in_table = True
            continue
        if in_table and line.lstrip().startswith("#"):
            break
        if in_table and line.strip().startswith("|"):
            cells = [c for c in line.strip().strip("|").split("|")]
            if len(cells) < 2:
                continue
            types = re.findall(r"`([^`]+)`", cells[0])
            statuses = re.findall(r"`([^`]+)`", cells[1])
            if types and statuses and types[0] not in ("type",):
                for t in types:
                    vocab[t] = set(statuses)
    if mapping:
        vocab.update({t: set(s) for t, s in mapping.statuses.items()})
    return vocab


class Index:
    """Resolve wikilink targets the way Obsidian does, case-insensitively."""

    def __init__(self, files, aliases=None):
        self.by_name = {}
        self.paths = {}
        for rel in files:
            low = rel.lower()
            self.paths[low] = rel
            if low.endswith(".md"):
                self.paths[low[:-3]] = rel
            self.by_name.setdefault(os.path.basename(low), []).append(rel)
            if low.endswith(".md"):
                self.by_name.setdefault(os.path.basename(low)[:-3], []).append(rel)
        # An alias resolves only a bare-name link, never a path link.
        for rel, names in (aliases or {}).items():
            for name in names:
                hits = self.by_name.setdefault(name.lower(), [])
                if rel not in hits:
                    hits.append(rel)

    def resolve(self, target):
        t = target.strip().lower().replace("\\", "/")
        t = t[:-3] if t.endswith(".md") else t
        if "/" in t:
            if t in self.paths:
                return [self.paths[t]]
            return [r for r in set(self.paths.values()) if r.lower().endswith("/" + t)
                    or r.lower().endswith("/" + t + ".md")]
        return self.by_name.get(t, [])


def load_ignored(root):
    """Patterns from the vault's root .gitignore; negations are not supported.

    Each pattern is (matcher, dir_only, anchored). As in git, a pattern with a
    slash before its end is matched against the path from the vault root, and
    one without is matched against a name at any depth. Patterns that cannot be
    compiled (such as a reversed character range like [z-a]) are skipped so a
    malformed .gitignore line never stops the check.
    """
    try:
        with open(os.path.join(root, ".gitignore"), encoding="utf-8") as fh:
            lines = fh.read().splitlines()
    except OSError:
        return []
    patterns = []
    for line in lines:
        line = line.strip()
        if not line or line.startswith(("#", "!")):
            continue
        dir_only = line.endswith("/")
        line = line.rstrip("/").lower()
        if line.startswith("**/"):
            line = line[3:]
        anchored = "/" in line
        line = line.lstrip("/")
        if line:
            try:
                matcher = re.compile(fnmatch.translate(line)).match
            except re.error:
                continue
            patterns.append((matcher, dir_only, anchored))
    return patterns


def ignored_path(rel, patterns, is_dir):
    """True when a vault-relative path or one of its folders is gitignored."""
    parts = [p for p in rel.lower().split("/") if p]
    for i in range(len(parts)):
        folder = i < len(parts) - 1 or is_dir
        prefix = "/".join(parts[:i + 1])
        for matcher, dir_only, anchored in patterns:
            if dir_only and not folder:
                continue
            if matcher(prefix if anchored else parts[i]):
                return True
    return False


def is_ignored(target, patterns):
    """True when a path-style link points into a gitignored file or folder.

    Such targets are often missing on purpose (a clone without the local-only
    folder), so a missing hit there is not a broken link.
    """
    path = "/".join(p for p in target.lower().replace("\\", "/").split("/") if p)
    if "/" not in path or not patterns:
        return False
    # A link may leave out the .md of the file it points to.
    return any(ignored_path(p, patterns, is_dir=False) for p in (path, path + ".md"))


def link_target(raw):
    # Inside a Markdown table the alias pipe must be escaped: [[note\|alias]].
    target = raw.replace("\\|", "|").split("|", 1)[0].split("#", 1)[0].split("^", 1)[0]
    return target.strip()


def has_generator_marker(text):
    return any(line.strip() == GENERATED_MARKER for line in text.splitlines())


def run_checks(root, today):
    findings = []

    def add(check, rel, line, message):
        findings.append({"check": check, "severity": SEVERITY[check],
                         "path": rel, "line": line, "message": message})

    mapping, problem = load_mapping(root)
    if problem:
        print("warning: %s; using standard property names" % problem, file=sys.stderr)
    skipped = [TEMPLATES_REL + "/"]
    skipped += [f for f in (mapping.templates_folder, obsidian_templates_folder(root)) if f]
    ignored = load_ignored(root)
    files = []
    notes = []
    for rel, checked in walk(root, skipped, ignored):
        files.append(rel)
        if checked and rel.lower().endswith(".md"):
            with open(os.path.join(root, rel), encoding="utf-8", errors="replace") as fh:
                text = fh.read()
            # Keep generated health notes indexed for wikilinks, but skip
            # auditing them so their own links do not clear orphans or loop.
            if has_generator_marker(text):
                continue
            notes.append(Note(rel, text, mapping))
    index = Index(files, {note.rel: note.aliases() for note in notes})
    vocab = load_vocab(root, mapping)
    inbound = {}

    for note in notes:
        frontmatter_note = note.name.lower() not in NON_NOTE_NAMES
        check_fm = frontmatter_note and (
            note.body_start > 0 or note.rel.lower() not in OPTIONAL_FRONTMATTER_NOTES
        )
        masked = mask_code(note.text)

        for m in WIKILINK.finditer(masked):
            target = link_target(m.group(2))
            if not target:
                continue
            hits = index.resolve(target)
            line = line_of(masked, m.start())
            if not hits and not is_ignored(target, ignored):
                kind = "embed" if m.group(1) else "wikilink"
                add("broken-link", note.rel, line, "broken %s [[%s]]" % (kind, target))
            for hit in hits:
                if hit != note.rel:
                    inbound.setdefault(hit, set()).add(note.rel)

        if check_fm:
            check_frontmatter(note, vocab, today, add)
            for check_line, text in note.fm_lines:
                unquoted = re.sub(r'"[^"]*"|\'[^\']*\'', "", text)
                if "[[" in unquoted:
                    add("unquoted-wikilink", note.rel, check_line,
                        "wikilink in YAML is not quoted")

        if note.rel == "NOW.md" and len(note.lines) > NOW_MAX_LINES:
            add("now-too-long", note.rel, None,
                "NOW.md has %d lines (budget %d)" % (len(note.lines), NOW_MAX_LINES))

        if not note.rel.startswith("99-Meta/") and frontmatter_note:
            for m in INLINE_CODE.finditer(mask_code(note.text, inline=False)):
                content = m.group(2).strip()
                wiki = re.fullmatch(r"\[\[([^\[\]\n]+)\]\]", content)
                if wiki:
                    # Only a target that resolves is a real link written wrongly;
                    # a backticked example of link syntax stays legitimate.
                    if [h for h in index.resolve(link_target(wiki.group(1))) if h != note.rel]:
                        add("backtick-path", note.rel, line_of(note.text, m.start()),
                            "wikilink `%s` in backticks shows as code, not a link" % content)
                elif content.lower().endswith(".md") and "\n" not in content:
                    path = content[2:] if content.startswith("./") else content
                    if [h for h in index.resolve(path) if h != note.rel]:
                        add("backtick-path", note.rel, line_of(note.text, m.start()),
                            "note path `%s` should be a wikilink" % content)

        check_secrets(note, add)

    for note in notes:
        low = note.name.lower()
        if (low in ORPHAN_EXEMPT_NAMES or note.rel.startswith(("99-Meta/", "00-Inbox/"))
                or "/" not in note.rel):
            continue
        if note.rel not in inbound:
            add("orphan", note.rel, None, "no other note links here")

    for note in notes:
        if note.name.lower() in NON_NOTE_NAMES:
            continue
        status = (note.get("status") or "").lower()
        updated = parse_date(note.get("updated"))
        if (updated and status not in CLOSED_STATUSES
                and (note.get("type") in STALE_TYPES or note.get("nature") == "living")
                and note.get("nature") != "snapshot"):
            age = (today - updated).days
            if age > STALE_DAYS:
                add("stale-living", note.rel, None,
                    "living note not updated for %d days" % age)
        if note.rel.startswith("00-Inbox/"):
            stamp = parse_date(note.get("created")) or updated
            if stamp and (today - stamp).days > INBOX_DAYS:
                add("inbox-aging", note.rel, None,
                    "inbox item is %d days old" % (today - stamp).days)
    return findings, len(notes)


def parse_date(value):
    if value and re.match(r"^\d{4}-\d{2}-\d{2}$", value):
        try:
            return dt.date.fromisoformat(value)
        except ValueError:
            return None
    return None


def check_frontmatter(note, vocab, today, add):
    key = note.key
    missing = [k for k in REQUIRED if k not in note.fm or not note.fm[k][0]]
    types = {(t or "").lower() for t in (note.raw("type"), note.get("type"))}
    if types & note.mapping.stateless_types:
        missing = [k for k in missing if k != "status"]
    for name in missing:
        add("missing-field", note.rel, None, "missing frontmatter field '%s'" % key(name))
    status = note.get("status")
    ntype = note.get("type")
    raw_status = note.raw("status")
    raw_type = note.raw("type")
    if status:
        # A Vault Conventions table may list the vault's own type words; the
        # mapped standard type is checked otherwise.
        known = [(t, s) for t, s in ((raw_type, raw_status), (ntype, status)) if t in vocab]
        if re.search(r"\s", raw_status):
            add("status-vocabulary", note.rel, note.fm["status"][1],
                "%s '%s' contains spaces; use one kebab-case token" % (key("status"), raw_status))
        elif known and not any(s in vocab[t] for t, s in known):
            add("status-vocabulary", note.rel, note.fm["status"][1],
                "%s '%s' is not allowed for %s '%s'"
                % (key("status"), raw_status, key("type"), raw_type))
    for name in DATE_KEYS:
        value = note.get(name)
        if value and value != PLACEHOLDER_DATE and parse_date(value) is None:
            add("bad-date", note.rel, note.fm[name][1],
                "%s '%s' is not a valid YYYY-MM-DD date" % (key(name), value))
    if ntype == "decision" and status == "superseded":
        entry = note.fm.get("superseded_by")
        if not entry or not (entry[0] or entry[2]):
            add("superseded-without-link", note.rel, None,
                "superseded decision has no superseded_by")


def check_secrets(note, add):
    for number, line in enumerate(note.lines, 1):
        for m in SECRET_PREFIXES.finditer(line):
            add("secret", note.rel, number,
                "literal secret-like token (%d characters)" % len(m.group(0)))
        for m in SECRET_ASSIGNMENT.finditer(line):
            value = m.group(1)
            if PLACEHOLDER_VALUE.match(value) or not re.search(r"[^A-Za-z]", value):
                continue
            add("secret", note.rel, number,
                "literal secret-like value (%d characters)" % len(value))


def build_report(findings, notes_checked, today):
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    by_check = {name: sum(1 for f in findings if f["check"] == name) for name, _ in CHECKS}
    order = {name: i for i, (name, _) in enumerate(CHECKS)}
    findings = sorted(findings, key=lambda f: (order[f["check"]], f["path"], f["line"] or 0))
    return {
        "schema": 1,
        "generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "as_of": today.isoformat(),
        "score": {"errors": errors, "warnings": warnings, "notes_checked": notes_checked},
        "by_check": by_check,
        "findings": findings,
    }


def format_text(report):
    score = report["score"]
    out = ["Vault health: %d errors, %d warnings, %d notes checked"
           % (score["errors"], score["warnings"], score["notes_checked"])]
    current = None
    for f in report["findings"]:
        if f["check"] != current:
            current = f["check"]
            out.append("")
            out.append("[%s] %s (%d)" % (f["severity"], current, report["by_check"][current]))
        where = f["path"] + (":%d" % f["line"] if f["line"] else "")
        out.append("  %s - %s" % (where, f["message"]))
    return "\n".join(out)


def note_wikilink(rel):
    target = rel[:-3] if rel.lower().endswith(".md") else rel
    return "[[%s]]" % target


def format_health_note(report):
    score = report["score"]
    out = [
        "---",
        "type: state",
        "status: active",
        "updated: %s" % report["as_of"],
        "nature: snapshot",
        "---",
        "",
        GENERATED_MARKER,
        "",
        "# Vault Health",
        "",
        "> Generated by `vault_health.py` on `%s` (`%s`). Do not edit by hand; re-run the checker to refresh."
        % (report["as_of"], report["generated_at"]),
        "",
        "## Score",
        "",
        "| Metric | Count |",
        "|---|---:|",
        "| Errors | %d |" % score["errors"],
        "| Warnings | %d |" % score["warnings"],
        "| Notes checked | %d |" % score["notes_checked"],
    ]
    for severity, heading in (("error", "Errors"), ("warning", "Warnings")):
        out.extend(["", "## %s" % heading])
        group = [f for f in report["findings"] if f["severity"] == severity]
        if not group:
            out.extend(["", "None."])
            continue
        current = None
        for f in group:
            if f["check"] != current:
                current = f["check"]
                out.extend(["", "### `%s` (%d)" % (current, report["by_check"][current]), ""])
            where = " (line %d)" % f["line"] if f["line"] else ""
            # Wrap any [[...]] in messages as inline code so Obsidian does not
            # index broken targets from the report itself.
            message = WIKILINK.sub(r"`\g<0>`", f["message"])
            out.append("- %s%s — %s" % (note_wikilink(f["path"]), where, message))
    out.append("")
    return "\n".join(out)


def may_replace_note(target):
    if not os.path.lexists(target):
        return True
    if os.path.isdir(target) or os.path.islink(target):
        return False
    with open(target, encoding="utf-8", errors="replace") as fh:
        return has_generator_marker(fh.read())


def write_file(target, text):
    os.makedirs(os.path.dirname(os.path.abspath(target)), exist_ok=True)
    with open(target, "w", encoding="utf-8") as fh:
        fh.write(text)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Health check for an obsidian-agents vault.")
    parser.add_argument("vault", help="path to the vault root")
    parser.add_argument("--json", nargs="?", const="", default=None, metavar="PATH",
                        help="write the JSON report; without PATH, <vault>/99-Meta/health.json")
    parser.add_argument("--note", nargs="?", const="", default=None, metavar="PATH",
                        help="write the Health note; without PATH, <vault>/99-Meta/Health.md")
    parser.add_argument("--strict", action="store_true", help="exit 1 when there are errors")
    parser.add_argument("--today", metavar="YYYY-MM-DD", help="date used for ages (default: today)")
    args = parser.parse_args(argv)

    root = os.path.abspath(args.vault)
    if not os.path.isdir(root):
        print("error: %s is not a directory" % args.vault, file=sys.stderr)
        return 2
    today = dt.date.today()
    if args.today:
        today = parse_date(args.today)
        if today is None:
            print("error: --today must be YYYY-MM-DD", file=sys.stderr)
            return 2

    findings, count = run_checks(root, today)
    report = build_report(findings, count, today)
    print(format_text(report))

    note_target = None
    if args.note is not None:
        note_target = args.note or os.path.join(root, "99-Meta", "Health.md")
        # Refuse before the JSON report is written: hub-sync reads health.json,
        # so a refused run must not leave it disagreeing with the kept note.
        if not may_replace_note(note_target):
            print("error: refusing to overwrite %s without generator marker %s"
                  % (note_target, GENERATED_MARKER), file=sys.stderr)
            return 2
    if args.json is not None:
        write_file(args.json or os.path.join(root, "99-Meta", "health.json"),
                   json.dumps(report, indent=2) + "\n")
    if note_target is not None:
        write_file(note_target, format_health_note(report))
    if args.strict and report["score"]["errors"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
