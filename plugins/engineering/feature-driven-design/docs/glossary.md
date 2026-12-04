# Glossary

<!--
  Glossary of terms used throughout THIS repository — the Feature-Driven-Design template
  repo. Read this when you encounter an unfamiliar word in a PRD, Design, code comment, or
  task file. This product IS the spec, so its process terms are its domain terms; an
  adopter's glossary (seeded from .agent/templates/glossary.md) holds product terms only.

  Updated via:
  - `self-improve` proposals: when an agent uses a domain term not yet defined here
  - Manual edits when a term's definition shifts

  Convention: terms are sorted alphabetically. Each entry is one sentence (two if needed).
-->

## Terms

- **Abandoned** — a task status indicating the task was dropped; the task JSON's
  `why_abandoned` field must be non-empty and a `failed_attempts` entry appended before
  the status is set.
- **AGENTS.md** — the root-level discovery shim that every adopting repo carries; the
  first file a cold agent reads.
- **Blocked_by** — a list of task IDs (a JSON array in the task file) that must reach
  `done` or `review` before a blocked task can become `in_progress`.
- **Board** — the repo-wide rollup at `.agent/board.json` (per
  `features/templates/board.schema.json`): every feature and its tasks. Generated; the
  single endpoint a centralized dashboard or remote agent consumes.
- **Capability** — a logical thing the system does for users. Listed as a bullet in
  `docs/business.md` under `## Capabilities`. Not a folder; one-liner by default.
  Deep-dives live in `docs/capabilities/<name>.md`.
- **Capability doc** — an optional deep-dive at `docs/capabilities/<name>.md`, named
  after a capability bullet: free-form prose plus an optional `## Rules` section.
- **Changelog** — the `CHANGELOG/` folder at the template repo root; one file per
  release (`00N.md`) describing what changed, why, whether a repo must migrate
  (**Repo migration**), and the migration steps. Plugin-only; read by `onboard_repo`
  during an upgrade. See
  `CHANGELOG/Agent.md`.
- **Cold agent** — an agent with no prior context for this repo; expected to onboard
  itself by reading `AGENTS.md` and following the navigation graph.
- **Auto mode** — a run where the agent finishes a feature alone, with Opus at high effort
  making every decision and each one logged in `Decisions.md`. Chosen at `/to-feature`,
  `to-engineering` or `continue_task`. Started at `/to-feature`, it also writes and
  approves the PRD and Design. See `.agent/skills/auto-mode.md`.
- **Black-box validation** — `/to-validate`: scenarios written by an agent that never
  reads the code, run one per small agent, judged by their author into `Validation.md`.
  Covers regressions in existing behaviour and the new feature with its edge cases.
- **Self-review** — `/to-self-review-merge`: a reviewer that built nothing reviews a
  feature's pull request and settles its findings with an architect and a product owner
  agent; a script scores the risk from 0 to 100 into `Review.md` and a PR comment.
- **Risk score** — the 0 to 100 number that script computes from the size of the change,
  the sensitive areas it touches, gaps in the evidence, product uncertainty and the
  review's outcome. At or above `self_review.threshold` a person reviews.
- **Review gate** — a condition that sends a PR to a person whatever it scores: a change a
  revert does not undo, or missing evidence.
- **Parked issue** — a file in `.agent/issues/` for a problem found during other work
  that the task could be delivered without. Written by the `park-issue` skill, closed by
  `/to-pickup-issue`.
- **Decision log** — `Decisions.md` in a feature folder, written in auto mode: a section
  for the whole feature and one per task, plus product and design sections in a
  `/to-feature` run, so the user can judge what the agent decided.
- **Design gate** — the human approval moment when `Design.md` transitions from `status:
  draft` to `status: approved`. Required when the feature changes any UI;
  `to-engineering` does not run before it.
- **Engineering gate** — the approval moment when `Engineering.md` transitions from
  `status: draft` to `status: approved`. `continue_task` does not run before it. In auto
  mode the agent decides it and logs the decision.
- **Feature** — a numbered unit of work (`0NNN-slug/`) that delivers user- or
  developer-visible value. Contains `PRD.md`, `Engineering.md`, `Tasks.md` and at least
  one task file under `tasks/`, plus `Design.md` and `mockups/` when it changes UI.
- **Feature subfolders** — the fixed-name, lazily-created folders inside a feature
  besides `tasks/`: `scripts/` (manually runnable validation scripts), `perf/`
  (performance measurements), `reports/` (per-task write-ups), `validation/` (black-box
  scenarios and evidence). Names are fixed by the
  spec so a cold agent knows where a feature's evidence lives.
- **Feature flow** — the one way to create a feature: `/to-product-enforcement` → product
  gate → `/to-design` when UI changes → design gate → `to-engineering` → engineering gate
  → `continue_task`. `/to-feature` runs all of it from one idea. See
  `.agent/features/Agent.md`.
- **Perf record** — a measurement document under `features/0NNN-slug/perf/`, normally
  `baseline.md` (before the change) and `after.md` (after), each carrying the commands
  run, their raw output, the measured git SHA, and the dataset counts.
- **Product gate** — the human approval moment when `PRD.md` transitions from
  `status: draft` to `status: approved`. Nothing after the PRD runs before it.
- **Projection** — a file generated from the per-task JSON source of truth, never edited
  by hand. Three kinds: `Tasks.md` (human table, per feature), `tasks.json` (machine
  feed, per feature), `.agent/board.json` (repo-wide). Markdown projections carry a
  `<!-- Generated -->` header; JSON projections carry `"generated": true`.
- **Knowledge files** — the product knowledge the spec names under `docs/`:
  `business.md`, `architecture.md`, `glossary.md`, `capabilities/<name>.md`,
  `design-rules.md`. Updated by each feature's `NN-update-root-docs` task. Every other file
  in `docs/` belongs to the repo.
- **Propose-only** — the principle that `self-improve` writes proposals to
  `proposed-changes.md`; nothing is auto-applied to the knowledge files.
- **Rule** — an invariant the product must keep, in domain words. Lives in its capability
  doc's `## Rules`, or in `docs/business.md` `## Rules` when it spans capabilities.
- **Seed** — a file `onboard_repo` copies into an adopter *only when it is missing*, and
  never diffs afterwards, because its content is inherently per-repo: `AGENTS.md`,
  `docs/business.md`, `docs/architecture.md`, `docs/glossary.md`, `.agent/config.yml` and
  `.agent/proposed-changes.md`; their sources live in the plugin's `.agent/templates/`
  (and `.agent/proposed-changes.md`). The process files are never copied at all.
- **Self-improve** — the skill agents call mid-conversation to capture mistakes,
  decisions, terms, and patterns into `proposed-changes.md` for human review.
- **Soft lock** — `status: in_progress` on a task; signals to other agents that someone
  is working on it. Not enforced by any mechanism.
- **spec_version** — the version of the Feature-Driven-Design system. A monotonic
  integer in the plugin's `.agent/SPEC.md` frontmatter, next to `min_data_version`, the
  oldest repo data shape it reads.
- **data_version** — the shape of one adopting repo's data, stamped in its
  `.agent/fddd.yml` by `onboard_repo` alone. Every command compares it with the plugin's
  `spec_version` and `min_data_version` before it starts.
- **Plugin root** — the folder of the installed fddd plugin version, written
  `<plugin root>` in the contracts. The process files are read only from there.
- **Task** — a granular, testable unit of engineering work. Source of truth is a JSON
  file at `.agent/features/0NNN-*/tasks/NN-slug.json`, conforming to
  `features/templates/task.schema.json`. Status, dependencies, prose, validation, and
  failed attempts are all structured fields.
- **Task report** — a per-task write-up at `features/0NNN-slug/reports/NN-slug.md`:
  what changed, the validation evidence, and any tooling drift hit along the way.
  Optional; keeps the narrative out of the task JSON's spec fields.
- **Task validation** — the skill at `.agent/skills/task-validation/SKILL.md` governing
  how `validation.checks` are written and executed. Core rule: a check must exercise
  runtime behavior, not the presence of text. Grep is never proof that code works.
- **touches** — frontmatter field on `PRD.md` listing capability names from
  `docs/business.md` that this feature affects, `new:<name>` marking one not listed yet.
  Used by `to-engineering` to validate the names and to pull in any relevant
  `docs/capabilities/` deep-dives.
- **Validation script** — a hand-authored, runnable check at
  `features/0NNN-slug/scripts/NN-slug/*.sh`. Written by `continue_task` when it manually
  exercises the task's runtime behavior; lets a human replay the same check later. Not a
  projection — never regenerated or overwritten. Shell by default.
