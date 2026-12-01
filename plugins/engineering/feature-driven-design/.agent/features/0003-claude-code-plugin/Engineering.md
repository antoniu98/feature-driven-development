---
status: approved           # draft → approved (the engineering gate)
feature_id: 0003
architect: owner + Claude
created_at: 2026-10-08
approved_at: 2026-10-08     # approved by the owner together with the migration plan
---

# Design: Ship Feature-Driven-Design as a Claude Code plugin (release 11)

## Approach

Copy the template repo, unchanged, into `fddd/plugins/engineering/feature-driven-design/`
and make that directory a plugin by adding only a manifest and thin entry points. The
plugin root **is** a complete template repo, so every relative path, the explicit
skeleton list, the changelog lookup and the bundle builder keep working without edits.
The entry points hold no content: each tells the agent to read the canonical file under
`${CLAUDE_PLUGIN_ROOT}/.agent/` and execute it, so there is still exactly one copy of
every command. The skills get no entry point at all (task 09), so they too exist once,
in `.agent/skills/`. On top of the move, one behavioural change ships as release
11: `onboard_repo` runs `enrich_repo`'s first pass itself on a brownfield repo, under a
rule that keeps ADR D20's safety guarantee.

## Architecture impact

- **Capabilities touched**:
  - **repo-onboarding** — new template precedence level (the plugin root), new
    `--no-enrich` flag, and the enrich step inside `onboard_repo` / the bundle.
  - **brownfield-enrichment** — its first pass now also runs from `onboard_repo`;
    `enrich_repo` itself is unchanged apart from "When to run".
  - **spec-distribution** — the plugin becomes the distribution channel; plugin version
    tracks `spec_version`; `install.sh` narrows to the template-home link.
- **New contracts**:
  - **Plugin layout.** `.claude-plugin/plugin.json` (name `feature-driven-design`,
    version `11.0.0`); `commands/<name>.md` for the six commands (names identical to
    the spec, so `/feature-driven-design:onboard_repo`). No `skills/` folder: the
    plugin registers no skills; `self-improve` and `task-validation` are reached
    through `Agent.md` and the command contracts, as in any adopter. Everything else
    is the template repo, verbatim.
  - **Entry-point contract.** A wrapper names the plugin root, the canonical file and
    `$ARGUMENTS`, and says repo-relative paths mean the target repo. It never restates
    the contract.
  - **Template precedence (6 levels, top wins).** `--from=<path>` →
    `$FEATURE_DRIVEN_DESIGN_HOME` → the Claude Code plugin's bundled template
    (`${CLAUDE_PLUGIN_ROOT}`) → `~/.feature-driven-design/` →
    `$SPEC_DRIVEN_DESIGN_HOME` (legacy) → `~/.spec-driven-design/` (legacy).
  - **Enrich-in-onboard rule.** After the per-file copy and the version stamp,
    `onboard_repo` runs `enrich_repo`'s first-run pass when **all** hold: no
    `--no-enrich`; the target is **brownfield** (`git ls-files --cached --others
    --exclude-standard` lists a path outside `.agent/`, `AGENTS.md`, `.gitignore`,
    `.gitattributes`, `LICENSE*`); at least one of `.agent/Business.md`,
    `.agent/Architecture.md`, `.agent/Vocabulary.md` is byte-identical to its seed. Only
    still-pristine knowledge files are written. A root `AGENTS.md` created by this very
    run gets its `## What this is` filled; a pre-existing one gets enrich's sentinel nav
    block. Otherwise the step prints why it skipped.
  - **ADR D27** supersedes D20: one command, two operations. The scaffold stays
    mechanical and safe to re-run; extraction runs automatically only against untouched
    seeds, and re-runs stay propose-only through `enrich_repo --refresh`.
  - **Versioning.** Plugin `version` = `<spec_version>.0.0`, in both `plugin.json` and
    the marketplace entry; bumped by every release.
- **Diagrams**:

```mermaid
flowchart TD
  A["/feature-driven-design:onboard_repo"] --> W["wrapper reads<br/>${CLAUDE_PLUGIN_ROOT}/.agent/commands/onboard_repo.md"]
  W --> T{"template:<br/>--from / env / plugin root / ~ / legacy"}
  T --> V{version check<br/>fresh · current · upgrade · downgrade}
  V --> C["per-file copy<br/>SEED vs VERBATIM"]
  C --> S["stamp spec_version"]
  S --> E{"brownfield AND a knowledge file<br/>still equals its seed AND no --no-enrich?"}
  E -- yes --> R["enrich_repo first pass<br/>(only pristine files)"]
  E -- no --> K["print skip reason"]
  R --> Z[summary]
  K --> Z
```

## Task breakdown

- `01-copy-into-plugin` — blocked_by: none. `git archive 248e876` into the plugin dir;
  parity with a fresh extract.
- `02-plugin-entry-points` — blocked_by: `01`. Manifest, six command + two skill
  wrappers, marketplace entry; `claude plugin validate`.
- `03-smoke-plugin-root` — blocked_by: `02`. Headless run proves discovery and
  `${CLAUDE_PLUGIN_ROOT}` substitution in command text.
- `04-onboard-runs-enrich` — blocked_by: `03`. The enrich-in-onboard rule in
  `onboard_repo.md`, `enrich_repo.md` and the bundle builder's own steps; proven by
  onboarding scenarios S1–S4 and S6, run after the release so they exercise its text.
- `05-release-011` — blocked_by: `03`. SPEC/README/AGENTS/Architecture/Business/
  changelog sweep, `install.sh`, `CHANGELOG/011.md`, bundle rebuild, projections.
- `06-marketplace-docs` — blocked_by: `05`. `fddd` README row + section; remove the
  stale root `.agent/templates/` copy.
- `07-isolated-install` — blocked_by: `05`. Marketplace add + install into a scratch
  `CLAUDE_CONFIG_DIR`; components and template files present.
- `08-e2e-scenarios` — blocked_by: `04`, `05`, `07`. Headless scenarios S5, S7, S8 (upgrade,
  `prd_to_feature` + `continue_task`, `chat_to_prd` + `self-improve`) against scratch
  repos with a scratch copy of the plugin.
- `09-drop-skill-wrappers` — blocked_by: `08`. Added 2026-10-13 at the owner's request:
  remove the two `skills/*/SKILL.md` wrappers 02 created, so each skill exists once;
  docs, bundle and the 01/02/03/07/08 scripts follow.

## Risks & open engineering questions

- **Plain-text `${CLAUDE_PLUGIN_ROOT}` substitution in command bodies** was unproven
  (the only local precedent used it inside a ```` ```! ```` block). Task 03 settles it
  before anything depends on it; fallback is an exec block / the skill base directory.
- **`CLAUDE.md` at the plugin root** draws a `claude plugin validate` warning (not loaded
  as plugin context). Kept on purpose: it is this repo's own dev instruction file,
  loaded when someone works inside the directory.
- **Installs are cached copies.** Task 07 showed a fresh install (Claude Code 2.1.293)
  copies the plugin to `plugins/cache/feature-driven-dev-marketplace/feature-driven-design/11.0.0/` —
  `.agent/` included — so edits reach installed sessions only through a version bump or
  a reinstall. (Older installs of this marketplace recorded the working-tree path
  instead.) The release process's plugin-version bump covers it.
- **Model-run scenarios are non-deterministic.** Scenario scripts assert on files and
  structure, never on prose, and run on Sonnet to prove the contracts suffice for a
  cheaper model.
- **Historical scripts** under `0001`/`0002` hard-code release-era paths and versions;
  they are evidence of their own release and are not edited.

## Validation strategy

The feature is done when: `claude plugin validate` passes for the plugin and the
marketplace; the plugin directory equals a fresh `git archive 248e876` except for the
files this feature lists; `./build-onboard-complete.sh` builds at `spec_version` 11; an
isolated install shows all eight components with the template files beside them; and
headless runs of the plugin's own commands pass S1–S8 (greenfield, brownfield,
brownfield with own `AGENTS.md`, idempotent re-run, upgrade from 10, `--no-enrich`,
`prd_to_feature` + `continue_task`, `chat_to_prd` + `self-improve`). Each task's
`scripts/<id>-<slug>/` holds the re-runnable proof.
