---
status: approved
feature_id: 0001
architect: owner + Claude
created_at: 2026-07-26
approved_at: 2026-07-26
---

# Design: Bootstrap the Feature-Driven-Design template repo

> **Note added 2026-07-28.** The repo this skeleton was merged from is referred to as
> `repo-b` throughout this feature. Its real name was redacted because no file under
> `.agent/` carries an adopter-specific name — the rule this feature's own
> `02-no-adopter-leakage.sh` enforces, whose denylist still holds the real names because
> that script is the enforcement. Nothing else about the record changed.

## Approach

Union merge of the two diverged lines, then make divergence structurally impossible.

The two sources were compared file by file (the bundle's embedded blocks extracted and
diffed against `repo-b/.agent/`). The differences turned out to be **additive on
both sides**, not conflicting:

| Line | Carried |
|---|---|
| `repo-b` @ v5 | `task-validation` wired into `prd_to_feature`, `continue_task`, `task.schema.json`, `TASK.json` |
| bundle @ v7 | `enrich_repo` (release 6), per-task `verify/*.sh` (release 7), `onboard_repo_complete` |

Only one line genuinely conflicted — `continue_task` step 7, where one side inserts
"capture verify scripts" and the other "follow the task-validation protocol". Both survive
as separate steps: validate per the skill, then record what you exercised.

Everything lands at `spec_version: 8`, and the bundle becomes a build artifact so the two
can never drift again.

## Architecture impact

- **Capabilities touched**: none — `Business.md` stays a placeholder skeleton by design
  (it is what `onboard_repo` copies verbatim), so this repo declares no capabilities of
  its own. Its identity lives in `README.md`.
- **New contracts**:
  - `features/0NNN-<slug>/scripts/NN-<slug>/*.sh` — replayable manual checks (renames
    release 7's `verify/`).
  - `features/0NNN-<slug>/perf/{baseline,after}.md` — before/after measurements.
  - `features/0NNN-<slug>/reports/NN-<slug>.md` — per-task write-ups.
  - `.agent/skills/task-validation/SKILL.md` — promoted into the canonical skeleton.
  - `build-onboard-complete.sh` — the bundle's only legitimate author.
- **Diagrams**:

```mermaid
flowchart LR
  subgraph sources[Diverged sources]
    A["repo-b/.agent<br/>spec_version 5<br/>+task-validation"]
    B["onboard_repo_complete.md<br/>spec_version 7<br/>+enrich_repo +verify/"]
  end
  A --> M[Union merge → spec_version 8]
  B --> M
  M --> T["feature-driven-design/.agent<br/>canonical source of truth"]
  T -->|build-onboard-complete.sh| BU[onboard_repo_complete.md<br/>GENERATED]
  T -->|onboard_repo| AD[adopting repos]
  BU -->|air-gapped adoption| AD
```

## Task breakdown

- `01-scaffold-skeleton` — lay down the generic skeleton from the best version of each file
- `02-merge-spec-v8` — merge `SPEC.md` to version 8
- `03-feature-evidence-subfolders` — `scripts/` + `perf/` + `reports/` and their templates
- `04-promote-task-validation` — skill into the skeleton, referenced from the commands
- `05-template-meta` — `README.md`, `request.md`, `CHANGELOG/`, the builder script
- `06-verify-consistency` — prove the repo is internally consistent and the bundle round-trips

## Risks & open engineering questions

- **The bundle can silently drift from the canonical files.** Mitigated by generating it
  and by a round-trip check (extract every embedded block, diff against source) in
  task 06's scripts.
- **Adopters on v5/v6/v7 have `verify/` folders.** `onboard_repo` never touches feature
  folders, so the rename is a hand step; it is written into `CHANGELOG/008.md` Migration.
- **Cross-file references rot** (a command pointing at a template that was renamed). Task
  06 checks every relative path referenced from `.agent/` resolves.
- **`docker-logs` is named in `continue_task`** but is a harness-level skill, not part of
  the skeleton. Left as-is: the reference is conditional ("where containers are
  involved") and `task-validation` phrases it as "if a project skill exists".

## Validation strategy

The feature is done when: every internal link and referenced path in `.agent/` resolves;
every JSON file parses and the schemas are valid JSON Schema; `SCRIPT.sh` passes
`bash -n`; the generated bundle's 24 embedded blocks are byte-identical to their sources;
and no `verify/` references remain outside the changelog's historical notes. All of it is
runnable, so the checks live in `scripts/06-verify-consistency/`.
