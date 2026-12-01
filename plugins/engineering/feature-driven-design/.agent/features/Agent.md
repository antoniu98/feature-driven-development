# `.agent/features/` — feature lifecycle

`<plugin root>` is the fddd plugin's folder; this file is `<plugin root>/.agent/features/Agent.md`.

In an adopting repo this folder holds **one subfolder per feature** and a `.gitignore`.
This hub document and `templates/` live in the fddd plugin (`<plugin root>/.agent/features/`),
not in the repo.

## Folder convention

```
features/
├── Agent.md                  ← you are here (plugin only)
├── 0001-init-repo/
│   ├── PRD.md                ← markdown (product gate)
│   ├── Simple.md             ← instead of the gate files, for a /to-simple-thing run
│   ├── Design.md             ← markdown (design gate), when UI changes
│   ├── mockups/              ← openable HTML, one per screen, when UI changes
│   ├── Engineering.md        ← markdown (engineering gate)
│   ├── Decisions.md          ← auto mode only: feature + per-task decision log
│   ├── Validation.md         ← black-box verdict from /to-validate, when it ran
│   ├── validation/           ← LAZY. Scenarios.md + one evidence folder per scenario
│   ├── Review.md             ← PR review verdict and risk score from /to-self-review-merge
│   ├── review/               ← LAZY. findings.json, notes.md, the PR comment
│   ├── Tasks.md              ← GENERATED human view; do not edit
│   ├── tasks.json            ← GENERATED per-feature machine feed; do not edit
│   ├── tasks/
│   │   ├── 01-<slug>.json    ← SOURCE OF TRUTH (task.schema.json)
│   │   ├── 02-<slug>.json
│   │   └── …
│   ├── scripts/              ← LAZY. Manually runnable validation scripts
│   │   ├── 01-<slug>/        ← one folder per task, matching its id-slug
│   │   │   └── *.sh          ← not generated; see "Validation scripts" below
│   │   └── …
│   ├── perf/                 ← LAZY. Performance measurements
│   │   ├── baseline.md       ← BEFORE numbers + the commands behind them
│   │   └── after.md          ← AFTER numbers, same instruments and dataset
│   └── reports/              ← LAZY. Per-task write-ups
│       └── 01-<slug>.md      ← what changed + validation evidence
├── 0002-<slug>/
└── templates/                ← plugin only
    ├── DESIGN.md
    ├── ENGINEERING.md
    ├── DECISIONS.md          ← auto mode decision log skeleton
    ├── TASKS.md              ← human-view render template
    ├── TASK.json            ← per-task skeleton
    ├── SCRIPT.sh            ← validation-script skeleton
    ├── PERF.md              ← perf-measurement skeleton
    ├── REPORT.md            ← per-task report skeleton
    ├── task.schema.json     ← the task contract
    └── board.schema.json    ← the board rollup contract
```

(The repo-wide rollup `.agent/board.json` is generated alongside, one level up.)

`scripts/`, `perf/`, and `reports/` are **lazy but fixed-name**. Nothing scaffolds them;
create one the moment the feature needs it, and never invent a different name for the
same purpose (no `verify/`, no `benchmarks/`, no `notes/`). A cold agent looks in exactly
these three places for a feature's non-projection evidence.

## Commit scope

`features/.gitignore` keeps a feature's evidence local, so a PR holds only the durable
files.

- **Committed:** `PRD.md`, `Design.md`, `mockups/`, `Engineering.md`, `Decisions.md`,
  `tasks/*.json`, `Tasks.md` (a status table with no check output), `.agent/board.json`.
- **Local, gitignored:** `scripts/`, `perf/`, `reports/`, `validation/`, `Validation.md`,
  `review/`, `Review.md`, the per-feature `tasks.json`.

Evidence is still written where the sections below say; it just isn't staged. Agents never
commit it, and never force-add it.

## Numbering

- Folders are named `0NNN-<slug>` where `0NNN` is a zero-padded sequence number and
  `<slug>` is a short kebab-case description of the feature.
- The number increments monotonically. `/to-product-enforcement` picks `(max existing N) + 1`.
- Numbers are **never reused**, even if a feature is abandoned. Abandoned features keep
  their folder; `PRD.md` should be updated to explain the abandonment.

## Creating a feature

Every feature follows one path. All its documents live in its folder, and each step reads
what the one before produced.

`/to-feature <idea>` runs all five steps in order from one command. In manual mode it
pauses at each gate. In auto mode the agent answers the product questions and clears
every gate itself, per `<plugin root>/.agent/skills/auto-mode.md`.

1. **Product.** `/to-product-enforcement` (plugin `to-product-enforcement`) interrogates the idea
   and writes `PRD.md` with `status: draft`. The user sets `status: approved` — the
   **product gate**.
2. **Design.** `/to-design` (plugin `product-design`) is required whenever the feature
   changes any UI, which the PRD records as `design: required`. It follows the app's
   existing design, writes `Design.md` and `mockups/*.html`, and iterates with the user,
   who sets `status: approved` — the **design gate**. A feature with `design: none` skips
   this step.
3. **Engineering.** `to-engineering` asks for manual or auto mode, then writes
   `Engineering.md` and the task JSONs. The user sets `status: approved` — the **engineering
   gate**. In auto mode the agent decides this gate.
4. **Build.** `continue_task` gives an agent the feature's context and executes the next
   task, or in auto mode every task, per `<plugin root>/.agent/skills/auto-mode.md`.
5. **Close.** The last two tasks are always `NN-revalidate-feature`, which re-runs every
   check, the full test suite and every acceptance criterion from a clean state, and `NN-update-root-docs`, which
   brings `AGENTS.md` and the knowledge files in `docs/` in line with the feature. They
   change nowhere else.
6. **Validate.** `/to-validate` is the independent check: an author who never reads the
   code writes scenarios for regressions and for the new feature, one tester per scenario
   records evidence, and the author judges it into `Validation.md`. Optional on its own;
   `/to-feature` always runs it, before `NN-update-root-docs`.
7. **Review and merge.** `/to-self-review-merge` reviews the feature's pull request: a
   reviewer that built nothing settles its findings with an architect and a product owner
   agent, and a script scores the risk from 0 to 100 into `Review.md` and a PR comment.
   A gate (infrastructure, data, secrets, the agents' own rules, missing evidence) or a
   score at or above the threshold sends the PR to a person, with what needs their
   review. Otherwise it merges, only when `self_review.merge` is `auto`. Optional;
   `/to-feature` runs it last when `self_review.run` says so.

### When to skip the feature folder entirely

If the work is a single trivial change (fix a typo, bump a version, tweak a doc),
skip the spec — just make the edit. The feature/task machinery is for work worth
tracking. Use judgment: anything you'd want to find later via `git log` is probably
worth a feature folder; anything you wouldn't is fine to land directly.

### Invariants

The following must hold — these are what make the spec the spec:

- Folder name is `0NNN-<slug>` with a monotonically-increasing number; numbers are
  never reused (see Numbering above).
- Per-task files are JSON conforming to `<plugin root>/.agent/features/templates/task.schema.json` — required fields
  include `description`, `deliverable`, `validation` (`mode` + `checks`); `dependencies`
  and `failed_attempts` as needed.
- `validation.checks` are authored and executed per the **task-validation skill**
  (`<plugin root>/.agent/skills/task-validation/SKILL.md`): checks exercise runtime behavior
  (curl/grpcurl/browser/SQL/tests) covering happy path, error paths, and edge cases; UI
  checks run in a real browser correlated with server logs; grep/text search is never
  proof of functionality.
- Feature evidence goes in the fixed-name subfolders — `scripts/` (replayable checks),
  `perf/` (measurements), `reports/` (write-ups). No other names for those purposes.
- The per-task JSON `status` field is the single source of truth for status.
  `Tasks.md`, `tasks.json`, and `.agent/board.json` are generated projections — never
  edit them by hand.
- On abandonment of an approach, append a `failed_attempts` entry
  (`{date, tag, tried, failed_because, lesson, next_agent?}`). Non-negotiable.
- Any capability name in a PRD's `touches:` must exist as a bullet in `docs/business.md`, or
  be marked `new:<name>`. The feature's last task adds it.
- In auto mode, every decision goes in `Decisions.md` when it is made, and the approved
  PRD and Design stay fixed.

## Status flow

Task statuses (per-task JSON `status` field): `todo` → `in_progress` → `review` →
`done`. Plus `blocked` (with `blocked_by` list) and `abandoned` (with `why_abandoned`
set).

`Tasks.md`, `tasks.json`, and `.agent/board.json` are **projections** of the per-task
JSON. They are regenerated by `continue_task` (and `to-engineering`). Never edit them by
hand.

## Failed attempts

Whenever an agent abandons an approach on a task, it appends an entry to the task's
`failed_attempts` array (newest first: `{date, tag, tried, failed_because, lesson,
next_agent?}`). This is non-negotiable — the next agent reads it to avoid repeating the
dead end. See `<plugin root>/.agent/features/templates/task.schema.json` for the field contract.

## Validation scripts (`scripts/`)

While executing a task, if `continue_task` manually exercises real runtime behavior
(curl'd an endpoint, ran a migration, queried the DB, drove a CLI, ran a job) to check
the deliverable, it captures that check as a script under
`scripts/<task-id>-<task-slug>/` — a sibling of `tasks/`, not a projection, never
overwritten. The point is that **you can re-run it by hand** whenever you want to see
the behavior for yourself.

- One folder per task, named after that task's `id-slug` (matches its `tasks/NN-*.json`).
- **Multiple scripts per task, not one** — one per distinct case (happy path, edge case,
  error case): `01-happy-path.sh`, `02-empty-query.sh`.
- **Shell by default.** Only reach for another language if the check genuinely can't be
  done in shell.
- If a manual credential is needed (OTP, JWT, session cookie), fail fast with
  instructions rather than guessing: `TOKEN="${TOKEN:?Set TOKEN — get one via <how>}"`.
- Skip entirely for pure refactors or type-only tasks with no runtime surface to check.

Start from `<plugin root>/.agent/features/templates/SCRIPT.sh`. See `<plugin root>/.agent/SPEC.md` §4 for the full conventions.

## Performance measurements (`perf/`)

Any feature that claims a performance outcome carries `perf/baseline.md` (captured
**before** a single line of the feature's code changes) and `perf/after.md` (same
instruments, same dataset, same scenarios). Each records the commands run, their raw
output, the git SHA measured, and the dataset counts. A performance claim with no
before/after pair here is an assertion, not evidence.

Start from `<plugin root>/.agent/features/templates/PERF.md`.

## Task reports (`reports/`)

`reports/<task-id>-<task-slug>.md` holds the narrative a task JSON shouldn't: what
changed file by file, the validation evidence (actual output), and any tooling drift or
workaround hit along the way. The task JSON stays a precise spec; the report carries the
story. Optional — write one when the work had a story worth telling.

Start from `<plugin root>/.agent/features/templates/REPORT.md`.

