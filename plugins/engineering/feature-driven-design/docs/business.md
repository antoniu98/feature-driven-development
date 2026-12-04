# Business

<!--
  Product POV of THIS repository — the Feature-Driven-Design template repo.

  NOT the skeleton. The generic placeholder that onboard_repo copies into adopting repos
  lives at .agent/templates/business.md. Edit that one to change what adopters start with;
  edit this one to describe this repo.

  Per-capability shape:
    - **<name>** — <one-liner>. *Status: <live|beta|planned|deprecated>. Surface: <where users encounter it>.* [Deep dive](capabilities/<name>.md)
  Bold name + one-liner are mandatory. Italic metadata and the deep-dive link are optional.
  Names are kebab-case and stable; PRD `touches:` references them by name.
  Agent parser regex: ^- \*\*([a-z-]+)\*\*

  Updated via: a feature's NN-update-root-docs task or self-improve proposals.
  This file describes what the product IS NOW. Past plans live in feature folders.
-->

## What this is

Feature-Driven-Design is a portable file structure — a root `AGENTS.md`, the product
knowledge in `docs/` and the working process in `.agent/` — that makes a codebase legible to an AI agent without per-repo configuration in each
agent harness. A cold agent reads `AGENTS.md`, follows the graph, and can pick up the
right task in the right way even if the person who set the repo up is offline.

This repository is the canonical template: where the specification, the command
contracts, the skills and the artifact templates are authored, versioned, and released.
Adopting repos install the plugin, which holds the only copy of the process; `onboard_repo`
seeds their own files, and they re-run it only when a release must migrate their data. The repo dogfoods its own system — every change here goes
through a PRD, a Design, task JSONs and recorded evidence, so the spec is continuously
tested by being used.

## Who uses it

- **Engineers adopting the system** — get a repo an AI agent can work in productively
  from the first message, without re-explaining the project every session.
- **AI coding agents** — get a navigation graph, an unambiguous "what to work on next",
  and a validation contract that says what counts as proof a task is done.
- **Spec maintainers (this repo)** — get a versioned, released artifact with a changelog
  and a migration path for every adopter.
- **Reviewers and newcomers** — get product intent (`PRD.md`), design intent (`Design.md`,
  `mockups/`), engineering intent (`Engineering.md`), the agent's own choices
  (`Decisions.md`) and evidence (`scripts/`, `perf/`, `reports/`) as durable files instead
  of chat history.

## Capabilities

- **repo-onboarding** — seed a git repo's own files (`AGENTS.md`, the `docs/` knowledge
  files, `.agent/config.yml`) and its `data_version` stamp, idempotently, and migrate it
  when a release changes the shape of repo data. *Status: live. Surface: the
  `onboard_repo` command, `.agent/fddd.yml`, the SessionStart note, the `fddd` Claude
  Code plugin.*
- **brownfield-enrichment** — read an existing codebase and seed its knowledge files with
  real, sourced content instead of placeholders. *Status: live. Surface: step 7 of
  `onboard_repo` (automatic on brownfield repos), `onboard_repo --refresh`, and the
  `enrich_repo` contract both follow.*
- **feature-lifecycle** — take an idea to an approved PRD, an approved design when UI
  changes, an Engineering doc and a set of task JSONs, with explicit product, design and
  engineering gates. *Status: live. Surface: `/to-feature`, `/to-product-enforcement`, `/to-design`, the
  `to-engineering` command, `.agent/features/`.*
- **task-execution** — pick up the next unblocked task, execute it, validate it against
  runtime behavior, and record the evidence, one task at a time or the whole feature in
  auto mode. *Status: live. Surface: the `continue_task` command, the `task-validation` and
  `auto-mode` skills, the `park-issue` skill, `/to-validate`, `/to-pickup-issue`, `/to-simple-thing`,
  `scripts/`, `perf/`, `reports/`, `validation/`, `.agent/issues/`, `Decisions.md`.*
- **review-and-merge** — review a built feature's pull request with agents that did not
  build it, score its risk, and merge it or tell the user what needs their review.
  *Status: live. Surface: `/to-self-review-merge`, `Review.md`, `review/`, the
  `self_review.*` config keys.*
- **knowledge-curation** — keep the product, architecture, glossary and capability docs
  in `docs/` current: each feature's last task brings them in line with what it changed,
  and agents propose edits in between rather than editing silently. *Status: live.
  Surface: `docs/business.md`, `docs/architecture.md`, `docs/glossary.md`,
  `docs/capabilities/`, the `NN-update-root-docs` task, the `self-improve` skill,
  `proposed-changes.md`.*
- **spec-distribution** — version the spec as a monotonic integer, ship one copy of the
  process in the plugin so an update reaches every repo, and a changelog that says which
  releases need a repo migration. *Status: live. Surface: `SPEC.md` frontmatter
  (`spec_version`, `min_data_version`), the version check in `.agent/skills/config.md`,
  `CHANGELOG/`, the plugin manifest and its marketplace entry.*

## What's NOT in scope

- **Not a CLI binary.** The system is a specification plus markdown command contracts;
  each agent harness implements them in its own way.
- **Not a hooks framework.** Nothing regenerates on agent lifecycle events; projections
  are rebuilt lazily by whatever command reads or writes tasks.
- **Not an auto-applier.** `self-improve` proposes; a human applies. No canonical file
  mutates silently.
- **Not a code-restructurer.** `onboard_repo` never touches `src/`. Capabilities are
  documented at the knowledge-file layer; code stays where it is.
- **Not a project-management tool.** No estimates, assignees, sprints or burndown. The
  task graph exists to tell an agent what to do next, not to report on people.
- **Not hosted.** Everything is files in a git repo. There is no server, no account, and
  no telemetry. Tools that consume the spec are separate projects in their own repos.
