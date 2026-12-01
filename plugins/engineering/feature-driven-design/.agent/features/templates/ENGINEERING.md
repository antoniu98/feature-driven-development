---
status: draft           # draft → approved (the engineering gate)
mode:                   # manual | auto, chosen when to-engineering runs
feature_id:             # matches the folder prefix, e.g. "0003"
architect:              # name or agent identifier responsible for this document
created_at:             # ISO date when to-engineering ran
approved_at:            # ISO date of approval
---

# Engineering: <feature title>

## Approach

<One paragraph. The engineering strategy in plain language. What's the shape of the
solution? What pattern (if any) does it follow?>

## Architecture impact

- **Capabilities touched**: <list with rationale. Match the PRD's `touches:` frontmatter.
  If any capability has a `docs/capabilities/<name>.md`, link it here.>
- **New contracts**: <APIs, schemas, env vars, data types introduced. Each becomes a
  binding agreement the implementation must respect.>
- **Diagrams**: <mermaid block(s) if cross-capability flow or new data flow.>

```mermaid
%% optional — delete this block if no diagram needed
flowchart LR
  A[Caller] --> B[New endpoint]
  B --> C[Capability X]
```

## Task breakdown

<Bullet list referencing tasks/NN-slug.json by id+slug. This is the high-level plan; the
canonical detail lives in each task file under `tasks/`. The last two tasks are always
revalidate-feature and update-root-docs.>

- `01-<slug>` — <one line>
- `02-<slug>` — <one line>
- `NN-revalidate-feature` — re-run every check, the full test suite and every acceptance criterion from a clean state
- `NN-update-root-docs` — update root files to match what the feature changed

## Risks & open engineering questions

- <Things that could blow up. Performance unknowns. Edge cases.>
- <Questions deferred to first-task investigation.>

## Validation strategy

<How will we know the FEATURE works end-to-end (not just each task)? What's the
integration test or manual happy-path? This is the bar for marking the feature
complete.>
