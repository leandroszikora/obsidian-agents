---
type: decision
status: active
date: 2026-03-04
updated: 2026-03-04
related: ["[[Hike]]"]
---

# 2026-03-04 Store hikes as plain Markdown files

## Context

The log must work offline, survive the app being abandoned and be readable by the hiker's own tools.

## Decision

Each [[Hike]] is one Markdown file with YAML frontmatter. The app keeps no database.

## Alternatives Considered

- A local SQLite database: faster queries, but opaque to other tools.
- A hosted backend: needs an account, which breaks the offline goal.

## Consequences

Search scans files, so it may slow down past a few thousand hikes. Revisit then.
