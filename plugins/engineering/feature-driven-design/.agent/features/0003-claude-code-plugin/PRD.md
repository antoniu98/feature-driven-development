---
status: approved           # draft → approved (the product gate)
feature_id: 0003
created_at: 2026-10-08
approved_at: 2026-10-08     # approved by the owner together with the migration plan
touches: [repo-onboarding, brownfield-enrichment, spec-distribution]
---

# PRD: Ship Feature-Driven-Design as a Claude Code plugin (release 11)

## Context

Feature-Driven-Design is distributed today by `install.sh`: it symlinks
`~/.feature-driven-design` to a working copy of the template repo and symlinks the six
`.agent/commands/*.md` files into `~/.claude/commands/`. Every machine needs a clone, a
script run, and the symlinks stay pointed at wherever that clone happened to live.

The owner keeps their Claude Code skills in one marketplace repo (`fddd`, marketplace
`feature-driven-dev-marketplace`), where each skill is an independently installable, versioned plugin.
The template repo is moving there, whole, as the `feature-driven-design` plugin.

Onboarding an existing codebase also takes two commands today: `onboard_repo` scaffolds
placeholders, then `enrich_repo` reads the repo and fills `Business.md`,
`Architecture.md` and `Vocabulary.md`. Forgetting the second leaves an adopter with
empty knowledge files, and there is no case where a brownfield adopter wants the
placeholders kept.

## Goal

Installing one plugin gives a user every Feature-Driven-Design command, and one
`onboard_repo` run fully onboards an existing codebase.

## User outcomes

- After this ships, a user runs `/plugin install feature-driven-design@feature-driven-dev-marketplace`
  and has `onboard_repo`, `onboard_repo_complete`, `enrich_repo`, `chat_to_prd`,
  `prd_to_feature` and `continue_task` — no clone, no `install.sh`, no symlinks. The
  `self-improve` / `task-validation` skills stay where adopters already reach them, in
  `.agent/skills/`, with no second copy in the plugin (the owner, 2026-10-13).
- After this ships, `onboard_repo` on an existing codebase also seeds draft, sourced
  knowledge files in the same run; `enrich_repo` is needed only for `--refresh`.
- After this ships, nothing an adopter has curated can be overwritten by that combined
  run: enrichment only replaces knowledge files still byte-identical to their seed.
- After this ships, every command behaves exactly as it did from the template clone —
  same contracts, same skeleton, same upgrade path — at `spec_version` 11.
- After this ships, a spec release also bumps the plugin version, so installers receive
  it through the marketplace.

## Out of scope

- Changing the skeleton an adopter receives (no new or removed files).
- Renaming the commands to kebab-case. Spec names stay snake_case.
- Moving the progress dashboard (`ui/`). It is its own adopted repo (ADR D25) and stays
  in the old `feature-driven-design` checkout (the owner, 2026-10-08). It keeps reading
  `$FEATURE_DRIVEN_DESIGN_HOME` / `~/.feature-driven-design`, which `install.sh` still
  links — to the plugin directory once re-run from there. Its "How it works" page still
  describes release 10's install and two-command onboarding; that copy change is not made
  here.
- Importing the template repo's git history into `fddd`. Files are copied; the owner
  commits.
- Touching the real `~/.claude/commands/` symlinks or `~/.feature-driven-design` link.
  The release's Migration section tells the owner what to change by hand.
- Fixing pre-existing defects found along the way (e.g. links to the missing
  `request.md`). They are listed in `reports/08-e2e-scenarios.md`, not fixed — and not
  staged in `proposed-changes.md`, which ships inside the bundle (ADR D26).

## Open questions

None open — decided with the migration plan:

- Plugin lives at `fddd/plugins/engineering/feature-driven-design/` and **is** the
  template root (the whole repo, unchanged layout), plus a manifest and thin wrappers.
- Wrappers point at the canonical files via `${CLAUDE_PLUGIN_ROOT}`; there is no second
  copy of any command or skill.
- `install.sh` keeps linking the template home, and stops linking commands.
- Plugin version is `<spec_version>.0.0`.
