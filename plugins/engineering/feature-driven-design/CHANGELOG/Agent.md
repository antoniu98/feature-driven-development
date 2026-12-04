# `CHANGELOG/` — release ledger

**Plugin-only.** This folder is never copied into an adopting repo. `onboard_repo`
reads it out of the plugin during an upgrade, to tell the adopter what changed between
their repo's `data_version` (or, before release 26, their `spec_version`) and the plugin's.

## Convention

- One file per release, integer-named and zero-padded to three digits: `001.md`,
  `002.md`, … The number matches the `spec_version` stamped in `.agent/SPEC.md`.
- The version is a **monotonic integer**. No decimals, no semver.
- Entries are append-only. Correcting a released entry is fine; renumbering is not.

## Entry format

```markdown
# Release <N>

**Date:** <ISO date>
**Type:** additive | breaking
**Repo migration:** none | required

## Summary
<What changed and why, in a few lines. Surfaced verbatim by onboard_repo during upgrade.>

## Changes
- <file or contract> — <what changed>

## Migration
<With Repo migration: none, write "None — update the plugin." With required: exactly
what `onboard_repo` changes in the repo's data and what the adopter must still do by
hand. This section is read aloud to the adopter; make it actionable.>
```

**Repo migration** says whether the release changes the shape of a repo's own data
(config keys, feature files, folders). `none`: a plugin update is all an adopter needs,
and `min_data_version` stays. `required`: `min_data_version` in `.agent/SPEC.md` becomes
`N`, every command stops in a repo whose `data_version` is lower, and `onboard_repo`
performs the Migration and re-stamps the repo. Entries before 026 have no such line: they
predate the stamp, and every repo they apply to migrates through 026.

## Release process

1. Edit the source files under `.agent/` (and `AGENTS.md` if the shim changed). If a
   command's purpose changes, update its wrapper's `description` (`commands/<name>.md`).
2. Bump `spec_version` in `.agent/SPEC.md` frontmatter, and add a short paragraph to its
   §9 version-scheme note. With **Repo migration: required**, also set
   `min_data_version` to `N`, and make `onboard_repo` perform the migration.
3. Bump `version` to `<N>.0.0` in `.claude-plugin/plugin.json` and in the
   `fddd` entry of the marketplace's `.claude-plugin/marketplace.json`.
4. Write `CHANGELOG/00N.md` using the format above.
5. Commit. Adopters get it with a plugin update and a session restart; they re-run
   `onboard_repo` only when the entry says **Repo migration: required**.

## History

Releases 001–007 predate this repo and have no entry files; their content is summarised
in `.agent/SPEC.md` §9. The ledger starts at [`008.md`](008.md).
