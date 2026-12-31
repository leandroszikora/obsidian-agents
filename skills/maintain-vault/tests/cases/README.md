# Shared Vault Health Test Cases

Each subfolder in this directory is a self-contained test case for the 12 `vault_health.py` rules, so both the Python reference checker and any second implementation (such as an Obsidian plugin) can run the exact same suite and compare findings.

## Case layout

```text
<case-name>/
├── expected.json   # Reference date, score, and expected findings
└── vault/          # Complete vault directory to audit
```

## `expected.json` schema

```json
{
  "description": "What the case verifies.",
  "as_of": "2026-12-20",
  "score": {
    "errors": 0,
    "warnings": 0,
    "notes_checked": 2
  },
  "findings": [
    {
      "check": "broken-link",
      "severity": "error",
      "path": "PROJECT.md",
      "line": 14,
      "message": "broken wikilink [[Falta]]"
    }
  ],
  "stderr_contains": "optional warning substring for invalid 99-Meta/obsidian-agents.json"
}
```

- `as_of`: `YYYY-MM-DD` date used for age-based checks (`stale-living`, `inbox-aging`).
- `score`: `{errors, warnings, notes_checked}` as reported by `vault_health.py`.
- `findings`: list of `{check, severity, path, line, message}` sorted by check order, `path`, and `line` (`null` treated as `0`).
- `stderr_contains` (optional): present only on invalid-config cases where `vault_health.py` prints a warning to stderr before falling back to standard property names. Non-CLI implementations may ignore this field while still matching `score` and `findings`.
