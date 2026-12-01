# How to work in this repo

This repo uses **Feature-Driven-Design** — a portable `docs/` + `.agent/` structure that teaches any
AI agent (and any human newcomer) how to be productive here from message #1.

## What this is

The **canonical template repo** for Feature-Driven-Design itself. The `.agent/` structure
here is both the thing this repo documents and the thing this repo uses — every change
is dogfooded through its own feature lifecycle. Adopting repos never get a copy of the
process: every command reads it from the installed plugin, and `onboard_repo` only seeds
a repo's own files. This repo is where the process is authored.

Currently at **`spec_version: 29`** (`min_data_version: 26`). See [`README.md`](README.md) for how to adopt it and
[`request.md`](request.md) for why it is shaped the way it is.

## The one thing that trips people up here

Files under [`.agent/templates/`](.agent/templates/) are **seeds copied into other
repos** — they must stay generic placeholders. The same-named files outside that folder
(`AGENTS.md`, `docs/business.md`, `docs/architecture.md`, `docs/glossary.md`) are
**this repo's own content** and describe Feature-Driven-Design. Editing one when you meant
the other either leaks this repo's identity into every adopter, or blanks this repo's
own docs. Check which side of `templates/` you are on before you type.

The repo root is also a Claude Code plugin: `.claude-plugin/`, `commands/` and
`skills/to-engineering/` are thin wrappers. Edit the canonical files under `.agent/`; never
put content in a wrapper. The plugin's own skills (`to-feature`, `to-design`, `to-validate`,
`to-self-review-merge`, `to-pickup-issue`, `to-simple-thing`, `fdd-config`, ...) live in `skills/`; `self-improve` and the other process skills live only
under `.agent/skills/`. `hooks/` holds the SessionStart note that tells a session in an
adopting repo where `<plugin root>` is. In a contract, a process file is always written
`<plugin root>/.agent/…`; a bare `.agent/…` path means the target repo's data.

## Onboarding — mandatory reads (3 files)

1. **This file.** (You're here.)
2. **The latest feature's `Tasks.md`.** Open `.agent/features/`, pick the highest
   `0NNN-*` folder that has a `Tasks.md`, read it. (Machines: read `.agent/board.json` instead.)
3. **The specific task** you'll work on: `tasks/NN-slug.json` — the source of truth.

If a task's `status: blocked`, check its `blocked_by` and look at those tasks first.

## Read these WHEN the trigger applies

- [`docs/glossary.md`](docs/glossary.md) — an unfamiliar term. The glossary is canon.
- [`docs/business.md`](docs/business.md) — a user-facing change, or to resolve a
  capability name in a PRD's `touches:`.
- [`docs/architecture.md`](docs/architecture.md) — the task spans capabilities,
  touches infrastructure, or you're unsure of cross-cutting constraints.
- [`.agent/SPEC.md`](.agent/SPEC.md) — **any change to the spec itself.** It is the
  contract; every command and template must stay consistent with it.
- `docs/capabilities/<name>.md` — when the parent feature's `touches:` names a capability
  with a doc and you're working in that area.
- [`.agent/skills/research.md`](.agent/skills/research.md) — before a decision that rests
  on a fact from outside the repo that may have changed since your training: a
  dependency at the pinned version, an external API, a standard, a policy.

## Available commands

See [`.agent/commands/`](.agent/commands/) for full contracts.

- **`onboard_repo`** — the one onboarding command: scaffold or upgrade this structure and,
  on an existing codebase, fill the knowledge files in the same run; `--refresh` proposes
  updates to them later, and migrates a repo when a release says it must. (`enrich_repo`
  is its internal extraction contract.)
- **`/to-feature`** — the whole flow from one rough idea: product, design, engineering,
  build. Manual mode pauses at each gate; auto mode decides everything and logs it.
- **`/to-product-enforcement`** — every feature starts here: interrogate the idea, then write
  its `PRD.md`. (Plugin: `to-product-enforcement`.)
- **`/to-design`** — required when the feature changes any UI: follow the existing design,
  write `Design.md` and HTML mockups. (Plugin: `product-design`.)
- **`to-engineering`** — define the feature technically: `Engineering.md` and tasks. Asks
  manual or auto mode.
- **`continue_task`** — give an agent the feature's context, then execute the next task (or
  one you specify).
- **`.agent/config.yml`** — your defaults: mode, worktree, commit and PR, validation, agents.
  Commands read it through [`.agent/skills/config.md`](.agent/skills/config.md).
- **`/fdd-config`** — show and edit `.agent/config.yml` in the terminal or a web page, with
  Save, Back to Defaults and Reset. (Plugin: `fdd-config`.)
- **`/to-validate`** — black-box check of a built feature: scenarios written without
  reading the code, run one per agent, judged into `Validation.md`.
- **`/to-self-review-merge`** — review a built feature's pull request, score its risk from
  0 to 100, then merge it or say what needs a person's review. Merges only when
  `self_review.merge` is `auto`.
- **`/to-pickup-issue`** — take one parked issue from `.agent/issues/` from open to
  closed: reproduce, root cause, agreed fix, proof, resolution in the issue file.
- **`/to-simple-thing`** — a fix or a small change that needs no PRD: one agent plans,
  builds and checks it into `Simple.md`, opens the PR, one fresh agent reviews it, and it
  merges when nothing is open and CI is green. Auto by default. Too big or risky → `/to-feature`.
- **`/end-and-improve`** — before ending a session: analyze the chat and propose ranked,
  evidence-backed improvements to skills, `CLAUDE.md`, memory and templates. Propose only.

## Hard rules

- **Read `.agent/config.yml` at the start of every operation.** Every command and skill
  re-reads the saved file fresh ([`.agent/skills/config.md`](.agent/skills/config.md)) and
  obeys it, including mid-run. Never read `config.draft.yml`: it is an unsaved edit.
  `/fdd-config` shows and edits it; edits apply only on Save.
- **The per-task JSON is the single source of truth.** `Tasks.md`, `tasks.json`, and
  `.agent/board.json` are generated projections — never hand-edit them.
- **Record `failed_attempts` before moving on.** When you abandon an approach, append
  `{date, tag, tried, failed_because, lesson, next_agent?}` to the task's array.
- **New decisions, terms, gotchas, patterns → call `self-improve`.** It proposes edits
  into [`.agent/proposed-changes.md`](.agent/proposed-changes.md). Propose only; the
  knowledge files in `docs/` change in one place, a feature's last task
  (`NN-update-root-docs`).
- **Stay on the task; park what you find on the way.** A problem the task can be
  delivered without (a bug elsewhere, a failing test that is not yours, a wrong doc, debt)
  is not fixed and not investigated: write it to `.agent/issues/` as
  [`.agent/skills/park-issue.md`](.agent/skills/park-issue.md) says and go back to the
  task. A problem that blocks the task is part of the task.
- **Grep is never proof that code works.** Write and run a task's `validation.checks`
  per [`.agent/skills/task-validation/SKILL.md`](.agent/skills/task-validation/SKILL.md):
  exercise real runtime behavior, capture actual output as evidence.
- **A feature's evidence has fixed homes** — `scripts/` (replayable manual checks),
  `perf/` (before/after measurements), `reports/` (per-task write-ups), `validation/`
  (black-box scenarios and evidence), `review/` (the PR review). Created lazily;
  never renamed.
- **Changing the spec means a release.** Bump `spec_version` in `.agent/SPEC.md`, add a
  `CHANGELOG/00N.md` entry with a **Repo migration** line and a Migration section, bump
  the plugin version (`<spec_version>.0.0`) in `.claude-plugin/plugin.json` and the
  marketplace entry. A release that changes the shape of repo data also raises
  `min_data_version`. See
  [`CHANGELOG/Agent.md`](CHANGELOG/Agent.md).

## Deep dive

[`.agent/Agent.md`](.agent/Agent.md) for the `.agent/` layout in this repo;
[`.agent/SPEC.md`](.agent/SPEC.md) for the canonical specification.
