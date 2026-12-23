# Knowledge and decision sync at archive

How step 9 of the `work-flow` skill turns a finished change folder into current truth (`02-Knowledge/`) and immutable *why* (`03-Decisions/`). The change folder keeps the history; these notes keep what is true now.

Folders, properties and status words below are the standard names. In a vault that declares its own in `99-Meta/obsidian-agents.json`, use the vault's words as the table in [SKILL.md](./SKILL.md#the-vaults-own-words) lists them.

## 1. Read the delta

Open the change's `spec.md`. Each bullet under `## ADDED`, `## MODIFIED` and `## REMOVED` is one scenario with a target note, written in `propose`:

```markdown
## ADDED
- **GIVEN** a device is offline **WHEN** the user saves **THEN** the change is queued and synced on reconnect. Target: [[Sync API]]

## MODIFIED
- **GIVEN** two devices edit the same note **WHEN** they sync **THEN** the newest edit wins and the other is kept as a conflict copy. Target: [[Sync API]] (was: the newest edit wins)

## REMOVED
- Manual "sync now" button. Target: [[Sync API]]
```

A bullet without a target: ask the user which `02-Knowledge/` note it belongs to, or whether it needs a new one.

## 2. Apply it to `02-Knowledge/`

| Delta | Target exists | Edit |
|---|---|---|
| ADDED | yes | Add a `### Scenario: <Name>` block with GIVEN / WHEN / THEN under `## Requirements & Scenarios` |
| ADDED | no | Create `02-Knowledge/<Capability>.md` from `99-Meta/Templates/Spec.md` (behavior) or `Concept.md` (a domain term), `status: active`, `created` and `updated` today |
| MODIFIED | yes | Rewrite the matching scenario in place so it states only the new behavior; do not keep the old text beside it |
| REMOVED | yes | Delete the matching scenario or rule |
| REMOVED | the whole note | Set `status: superseded` (spec) or `status: deprecated` (concept) and write the reason and the proposal link as the first body line. If a new note replaces it, link the new note there too |

On every knowledge note you edit or create:

- set `updated` to today;
- add the proposal to `related` as a quoted, folder-qualified link, for example `related: ["[[01-Work/03-offline-sync/proposal|Offline sync]]"]`, keeping existing entries;
- update `## Invariants` when the change adds or breaks a non-negotiable rule.

Knowledge notes say what is true; they do not tell the story of the change. Leave dates, "previously" and "now" wording out of them; the proposal and decisions keep that.

## 3. Record decisions in `03-Decisions/`

Write one decision for each choice `design.md` names as lasting (an alternative rejected for a reason that will matter later). Skip this step when the design names none.

1. Create `03-Decisions/YYYY-MM-DD Title.md` from `99-Meta/Templates/Decision.md`, with today's date in the file name, `date` and `updated`, and `status: active`. Fill Context, Decision, Alternatives Considered and Consequences from `design.md`. Add the proposal and the affected knowledge notes to `related`.
2. If the decision reverses an active one:
   - on the old decision, set `status: superseded`, `superseded_by: "[[YYYY-MM-DD New Title]]"` (quoted), and `updated` to today;
   - leave the old decision's body untouched; it records why things were the way they were;
   - name the old decision in the new one's Context.
3. If you think an older decision is reversed but the user did not say so, ask before superseding it.

## 4. Update the proposal and NOW.md

1. Add every created or edited knowledge and decision note to the proposal's `related`.
2. Tick the Archive Checklist, set `status: done`, `closed` and `updated` to today.
3. Set `design.md`, `spec.md` and `tasks.md` to `status: archived` with `updated` today.
4. In `NOW.md`, remove the change's line from `## Active Work`, add each new decision to `## Active Non-Negotiable Decisions`, and remove each superseded one (SKILL.md step 11).

## 5. Final check

- Every target named in `spec.md` was edited or created, or the user said to skip it.
- No knowledge note still states behavior the delta removed or modified.
- Every superseded decision has a quoted `superseded_by` that resolves to an existing note.
- `NOW.md` lists no superseded decision and no `done` work.
