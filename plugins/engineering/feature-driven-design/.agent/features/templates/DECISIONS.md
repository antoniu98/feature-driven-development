---
feature_id:             # matches the folder prefix, e.g. "0003"
started_at:             # ISO date the auto run started
finished_at:            # ISO date the auto run ended
---

# Decisions: <feature title>

## Outcome

<Written last. Tasks done and stuck, acceptance criteria passed and failed, decision count,
and the decisions most worth a second look.>

## Human checkpoints

- <AC-n — evidence gathered, what a person still has to judge. Or "None".>

## Product

<Only in a `/to-feature` run; delete otherwise. Every product question the agent answered
for the user, ending with the approval of `PRD.md`.>

### P1 — <the question>

- **Chose:** …
- **Rejected:** …
- **Why:** …
- **Sources:** …
- **Undo:** …
- **Decided by:** …

## Design

<Only in a `/to-feature` run with `design: required`; delete otherwise. Every design
choice the user would have been shown, ending with the approval of `Design.md`.>

### DS1 — <the question>

- **Chose:** …
- **Rejected:** …
- **Why:** …
- **Sources:** …
- **Undo:** …
- **Decided by:** …

## Feature

### F1 — <the question>

- **Chose:** <what was decided>
- **Rejected:** <other options, each with why not>
- **Why:** <the reasoning, tied to the PRD or code>
- **Sources:** <what was read for this decision (link, version, date checked), per
  `.agent/skills/research.md`. Leave the line out when nothing was>
- **Undo:** <how to reverse it, and what that costs>
- **Decided by:** <model and effort>

## 01-<task-slug>

### 01.1 — <the question>

- **Chose:** …
- **Rejected:** …
- **Why:** …
- **Sources:** …
- **Undo:** …
- **Decided by:** …

## 02-<task-slug>

No decisions.
