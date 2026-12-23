# Discovery Guide (Stage 1 of `init-vault`)

How to run the interview: what to ask, what to push back on, and how to decide which terms become concept notes. Nothing is written to disk during discovery.

## Rhythm

- Ask two or three questions per turn. Start broad (name, purpose), then narrow (objectives, non-goals, phase), then practical (repository, vault path).
- Reflect each answer back in one sharper sentence before moving on, so the user corrects you early.
- Keep a running list of terms the user keeps using; you will test them at the end.
- If the user already has a written description (a README, a pitch, notes), read it first and ask only about what it leaves open.

## Questions

| Item | Opening question | Follow-up when needed |
|---|---|---|
| Name | What do you call this project? | Is that the name you want on a dashboard next to your other projects? |
| Purpose | Why does this project exist, and who is it for? | What happens today without it? What would make it unnecessary? |
| Objectives | What has to be true for you to call this a success? | How would you check that it is done? By when, if there is a real deadline? |
| Non-goals | What will this project deliberately not do? | What is the nearest feature or audience you are saying no to? |
| Phase | What stage is it in right now? | What is the milestone you are working toward? |
| Next step | What is the very next thing you will do? | Can it be done in one or two sessions? |
| Repository | Is there a code repository? Is it public? | What is its slug or URL (for example `owner/repo`)? |
| Vault path | Where should the vault live on this computer? | Is that folder empty or new? Is it outside any code repository? |

## Challenges

Push back when an answer has one of these shapes, and offer a rewrite for the user to accept or change:

- **Slogan instead of purpose** ("the best way to manage X"): ask who has the problem and what they do today.
- **Feature list instead of purpose**: ask what the features are for, and put the features under objectives if they are outcomes.
- **Uncheckable objective** ("improve", "explore", "make it better"): rewrite into something with a visible end state ("Publish v1 with A and B", "Three users run it weekly").
- **Too many objectives** (more than five): ask which ones matter in the current phase; the rest can be work items later.
- **No non-goals**: propose one from the nearest adjacent scope you heard. If the user still has none, leave the section out.
- **Next step too big**: ask for the first piece that fits in one or two sessions.
- **Private path offered as `repo`**: explain that `repo` may reach a shared Hub, and ask for a slug or URL instead.

## The concept test

A term becomes a `02-Knowledge/` concept note only if all of these hold:

1. **It is domain language**: it names something in the project's world (a user role, an entity, a process, a rule), not a tool, a generic word, or a feature request.
2. **It will recur**: the user used it more than once, or work items and decisions will clearly need it.
3. **It needs a shared definition**: a newcomer or another agent could misread it, or the project uses it more narrowly than everyday speech.
4. **The user can define it now**: there is at least a one-sentence definition from the interview. If not, ask once; if it stays unclear, drop it and mention it under open questions.

Read the kept list back to the user with a one-line definition each, and let them remove or rename entries. Zero concepts is a valid result. Never create a note for a term just to fill `02-Knowledge/`.

## Confirmation summary

Show this, filled in, and ask for a yes or corrections:

```markdown
**Name**: <Name>
**Purpose**: <2–4 sentences>
**Objectives**:
- <objective 1>
- <objective 2>
**Non-goals**: <list, or "none (section left out)">
**Phase**: <phase>  ·  **Next step**: <next>
**Repository**: <slug or URL, or "none">
**Concepts** (02-Knowledge/):
- <Concept> — <one-line definition>
**Vault path**: <absolute path> (<new folder | existing empty folder>)

Files to write: the template tree, PROJECT.md, NOW.md, <N> concept notes<, and .obsidian-agents.local.json if you want the binding>.
```
