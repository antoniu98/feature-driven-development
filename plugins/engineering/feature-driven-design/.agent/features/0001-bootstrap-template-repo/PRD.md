---
status: approved
feature_id: 0001
created_at: 2026-07-26
approved_at: 2026-07-26
touches: []
---

# PRD: Bootstrap the Feature-Driven-Design template repo

## Context

The doc/feature-driven design system existed in three places and none of them was the
source of truth. `repo-b/.agent/` carried a working copy at `spec_version: 5`
with the `task-validation` skill wired into the commands. The harness-level command files
(`~/.claude/commands/onboard_repo.md`, `enrich_repo.md`) described a template repo that
did not exist. The self-contained bundle `onboard_repo_complete.md` was at version 7 with
`enrich_repo` and per-task verify scripts, hand-maintained, and its own maintainer note
admitted no template repo or builder existed.

The result was silent divergence: two lines of the spec, each with features the other
lacked, and no mechanism to notice or reconcile them.

`onboard_repo` is written against a template repo it expects at `~/.spec-driven-design`.
This repo becomes that template.

## Goal

`feature-driven-design` is the canonical Feature-Driven-Design template repo — generic,
project-agnostic, at a single merged `spec_version`, from which any repo can be onboarded
and later upgraded.

## User outcomes

- After this ships, cloning this repo to `~/.spec-driven-design` and running
  `onboard_repo` in any repository scaffolds the full structure.
- After this ships, an adopting repo's `continue_task` references a `task-validation`
  skill that actually exists in its own `.agent/`.
- After this ships, a feature's evidence has three fixed homes — `scripts/`, `perf/`,
  `reports/` — instead of whatever each repo invented.
- After this ships, the self-contained bundle is a build artifact, so the two lines
  cannot drift apart again.

## Out of scope

- Publishing the repo anywhere or wiring a distribution URL.
- Changing any adopting repo. `repo-b` migrates by re-running `onboard_repo`
  against this clone; that is a separate piece of work.
- The `pr-description` skill that exists in `repo-b/.agent/skills/` — no command
  references it; it stays repo-local.
- Reconstructing CHANGELOG entries 001–007. They do not exist on disk; the ledger starts
  at 008.

## Open questions

- Should `AGENTS.md` / `Business.md` / `Architecture.md` in this repo describe *this*
  repo, or stay as adopter-facing placeholders? Resolved during Design: they stay
  placeholders (they are the skeleton `onboard_repo` copies verbatim); this repo's own
  identity lives in `README.md` and `request.md`.
- Does `perf/` deserve to be in the spec, or is it a per-repo convention? Resolved:
  in the spec — a performance claim without a before/after pair is not evidence, and the
  fixed name is what makes it findable.
