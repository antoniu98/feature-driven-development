# `.agent/` — what lives here and why

This file is the **in-folder structural hub**: what lives in `.agent/` and which file to
open for what. For the canonical system-level specification, see [`SPEC.md`](SPEC.md). The
root [`AGENTS.md`](../AGENTS.md) is the cold-start discovery shim that points here.

This file lives in the fddd plugin. When you read it for a repo you work in, every
repo-side path below (`AGENTS.md`, `docs/`, `features/0NNN-*`, `issues/`,
`proposed-changes.md`, `board.json`, `config.yml`) means that repo's own file, not the
plugin's.

How work is done is split in two: the process (spec, commands, skills, templates) lives in
the fddd plugin, and each repo's `.agent/` holds its own record (config, features, issues).
What the product *is* — business, architecture, glossary, capability docs — lives in
[`docs/`](../docs/).

## Layout

```
.agent/                       (in an adopting repo: data only)
├── fddd.yml                  ← data_version stamp, written by onboard_repo
├── config.yml                ← preferences (seeded once)
├── proposed-changes.md       ← self-improve staging file (YAML list)
├── board.json                ← GENERATED repo-wide task rollup
├── issues/                   ← LAZY: problems found outside the task at hand, one file each
├── features/                 ← per-feature folders
│                               (each feature: tasks/ + lazy scripts/, perf/, reports/)
└── skills/, agents/          ← OPTIONAL: the repo's own skills; fddd never writes here

<plugin root>/.agent/         (the fddd plugin: the process, one copy for every repo)
├── Agent.md                  ← you are here
├── SPEC.md                   ← the canonical specification
├── commands/                 ← contract per command (one .md each)
├── features/                 ← features/Agent.md + templates/
├── skills/                   ← process skills (self-improve, task-validation, config, …)
└── templates/                ← seeds onboard_repo copies once into a repo
```

```
docs/                         ← product knowledge (other files here are the repo's own)
├── business.md               ← product POV + flat ## Capabilities list + ## Rules
├── architecture.md           ← engineering POV (cross-cutting concerns + ADRs)
├── glossary.md               ← domain terms, each mapped to its name in code
├── design-rules.md           ← LAZY: app-wide design rules, promoted by a feature
└── capabilities/<name>.md    ← LAZY: deep-dive per capability, with its ## Rules
```

## How to navigate

If you are…

- **Onboarding cold** → start at the root `AGENTS.md`, follow its mandatory reads.
- **Looking for a definition** → `docs/glossary.md` for product terms; `SPEC.md` §2 for
  the process terms (feature, task, gate, …).
- **Looking for what the product does** → `docs/business.md`. It opens with a "what this
  repo is / who uses it" framing, then has a flat `## Capabilities` section listing
  the things the system does for users, and the `## Rules` that span them.
- **Looking for how things are built** → `docs/architecture.md` for cross-cutting design
  (auth strategy, error handling, observability, ADRs). If a capability has a deep
  dive, it lives at `docs/capabilities/<name>.md`.
- **Looking for what to work on** → `features/0NNN-*/Tasks.md` (human view) for the
  latest feature, or `.agent/board.json` (machine rollup across all features).
- **Looking for proof something works** → that feature's `scripts/NN-<slug>/*.sh` (run
  them yourself), `perf/` (before/after measurements), `reports/NN-<slug>.md` (what
  changed and the evidence).
- **About to write or run a task's validation checks** → `skills/task-validation/SKILL.md`.
  Grep is never proof that code works.
- **About to modify code** → grep for the symbol. If a capability doc exists for the
  capability you're touching (referenced from the parent feature's `touches:`), read
  that first; its `## Rules` must still hold after your change.
- **Found a problem the task can be delivered without** → do not fix it. Write it to
  `issues/` as `skills/park-issue.md` says and go back to the task.
- **About to propose a doc change** → call the `self-improve` skill at
  `skills/self-improve.md`. It writes to `proposed-changes.md`. You do **not** edit
  the files in `docs/` directly.

## Mutator authority

This repo's `Tasks.md`, `tasks.json`, and `.agent/board.json` are **generated
projections**. Don't edit them by hand — your changes get blown away on the next
regeneration. The source of truth for every task is its `tasks/NN-*.json` file
(conforming to `features/templates/task.schema.json`).

The `commands/`, `skills/` and `features/templates/` files are the system spec. They live
only in the fddd plugin, one copy for every adopting repo, and are never copied into one.
To change them, change the plugin.

## Where to write

- New decisions, terms, rules, gotchas → propose via `self-improve` → `proposed-changes.md`.
- New feature → `/to-product-enforcement`, then see [`features/Agent.md`](features/Agent.md).
- New capability → mark it `new:` in the PRD's `touches:`, or propose via `self-improve`.
  A feature's `NN-update-root-docs` task adds the bullet to `docs/business.md`'s
  `## Capabilities` section. Do not edit `docs/business.md` anywhere else.
- New capability deep-dive → `docs/capabilities/<name>.md`, named after its bullet
  (no template, free-form, optional `## Rules`). Link it from `docs/business.md` only if
  it exists.

For a full understanding of how the system works (gates, lifecycle, command contracts),
read [`SPEC.md`](SPEC.md). Everything in this repo follows it.

