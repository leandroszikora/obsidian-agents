---
type: work
status: in-progress
format: note
escalate_on_start: false
area: import
priority: high
effort: m
created: 2026-03-09
updated: 2026-03-16
related: ["[[Hike]]", "[[2026-03-04 Store hikes as plain Markdown files]]"]
---

# Add GPX import to the hike log

## Goal

A hiker drops a GPX file from their watch into the app and gets a new [[Hike]] with distance, elevation gain and a date, without typing anything.

## Tasks

- [x] Parse track points from a GPX file.
- [ ] Compute distance and elevation gain from the track points.
- [ ] Write the result as a hike file, following [[2026-03-04 Store hikes as plain Markdown files]].
- [ ] Show an error that names the problem when a file has no track points.

## Notes

Two sample files live in the code repository's test folder: one with elevation and one without.
