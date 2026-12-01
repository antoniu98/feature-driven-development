---
status: approved           # draft → approved (the product gate)
feature_id: 0002
created_at: 2026-09-26
approved_at: 2026-09-26
touches: [repo-onboarding, spec-distribution]
---

# PRD: Make onboarding a new repo work again (release 10)

## Context

The template repo has sat untouched for about a month. The rename commit `4091301`
changed the display name and the UI's env var/path only — it never touched
`onboard_repo.md`, `SPEC.md` or `README.md`. Result: onboarding a fresh repo is broken
both on this machine and, separately, in the UI. Six root causes were verified, the
first five root-level (this feature) and the sixth confined to `ui/`:

1. **No working template link.** The default `~/.spec-driven-design` is a stale v8
   clone (commit `c35a897`, no `.agent/templates/`, origin points at a deleted repo).
   `~/.feature-driven-design` — what the UI already looks for — doesn't exist. This
   repo carries no git remote to clone from in the first place.
2. **Global commands stale.** `~/.claude/commands/{onboard_repo,onboard_repo_complete,
   enrich_repo,chat_to_prd,prd_to_feature,continue_task}.md` are regular-file copies
   from before v8, not symlinks — so a template update never reaches them.
3. **Skills deleted in the working tree.** `.agent/skills/self-improve.md` and
   `.agent/skills/task-validation/SKILL.md` are gone, so
   `build-onboard-complete.sh:57` exits "missing canonical file", onboarding copies
   nothing for skills, and the `AGENTS.md` seed links dangle.
4. **Name split.** Docs say `$SPEC_DRIVEN_DESIGN_HOME` / `~/.spec-driven-design`
   (`onboard_repo.md:15-26,214-224`, `SPEC.md:303,323-329,429,572`,
   `README.md:45,57,89`); the UI already says `$FEATURE_DRIVEN_DESIGN_HOME` /
   `~/.feature-driven-design` (`ui/app/onboard-preview.server.ts:23-39`). The two
   lines of the spec disagree on the one thing a fresh adopter reads first.
5. **Release 10 filename bug.** `onboard_repo.md:161` builds
   `CHANGELOG/00{N}.md` for the upgrade lookup, which yields `0010.md` at
   spec_version 10; the ledger convention (`CHANGELOG/Agent.md`) is 3-digit,
   zero-padded (`010.md`).

(A sixth root cause — the UI's onboarding preview reading seeds from the template's own
knowledge files instead of `.agent/templates/`, and not excluding `.agent/templates/`
from its walk — is UI-only and is tracked in `ui/.agent/features/
0009-onboarding-seed-source/`, not here.)

## Goal

Onboarding a fresh repo, and setting this repo up as the template on a new machine,
both work end-to-end again, at spec_version 10.

## User outcomes

- After this ships, a user sets up a machine once with `./install.sh`, which links
  `~/.feature-driven-design` and the six global commands to a working clone, instead of
  maintaining stale hand-copies.
- After this ships, `onboard_repo` resolves the template repo under its new name and
  env var, while the old `spec-driven-design` name and path still work as an honoured
  fallback — nobody's existing setup breaks on upgrade.
- After this ships, `.agent/skills/` exists again, so `build-onboard-complete.sh` builds
  and onboarding copies both skills into adopters.
- After this ships, an upgrade past v9 finds the right changelog file instead of
  looking for `CHANGELOG/0010.md`.
- After this ships, a greenfield `onboard_repo` run against this repo, and an upgrade
  run from a v9 skeleton, both complete cleanly and are proven by re-runnable scripts.

## Out of scope

Tier B–D from the approved plan — report only, do not fix in this feature:

- `SPEC.md` §4/§5/§6 still describing the pre-SEED copy model.
- `request.md` / missing `CHANGELOG` entries 002–006.
- `../CHANGELOG/` links breaking once copied into adopters.
- `proposed-changes.md` and the bundle timestamp always showing DIVERGENT (blocks UI
  Apply on upgrades).
- `continue_task` picking the highest-numbered todo task rather than the most blocked-on
  one.
- The hard-coded `docker-logs` reference.
- UI path traversal in PRD approve (`feature.tsx:74`).
- UI downgrade stamp handling.
- UI session-tail partial lines.
- UI dot-encoding issue.
- Broken `~/.claude/skills/{test-your-knowledge,ui-designer}` symlinks.
- `ui/.agent` still being on spec_version 9.
- Dual lockfiles.

## Open questions

None open — the following decisions were made by the owner before this PRD was written:

- Restore the two deleted skills via a plain `git restore`, not a rewrite.
- The template home becomes a symlink to a live working copy of this repo (via
  `install.sh`), not a separate `git clone` kept in sync by `git pull`.
- Rename the convention to `feature-driven-design`, keeping `spec-driven-design` names
  as a permanently honoured legacy fallback (not a deprecation with a removal date).
- Keep the existing vitest tests in `ui/` as-is; this feature does not touch test
  tooling.
- Scope is Tier A only (the six root causes above); Tier B–D are reported, not fixed.
