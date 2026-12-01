---
status: approved           # draft → approved (the engineering gate)
feature_id: 0002
architect: owner + Claude
created_at: 2026-09-26
approved_at: 2026-09-26
---

# Design: Make onboarding a new repo work again (release 10)

## Approach

Six independent, narrowly-scoped fixes landed as one release, in dependency order:
restore what was accidentally deleted (01), rename the template-home convention while
keeping the old one as a fallback (02), fix a one-line filename bug in the upgrade path
(03), add the missing per-machine setup script that the rename now makes possible (04),
cut the release that stamps all of it (05), and prove the whole path end-to-end against
both the real machine and disposable scratch repos (06). Nothing here changes the copy
model, the schema, or any adopter-visible file shape — it is entirely about making the
existing spec resolvable and reachable again.

## Architecture impact

- **Capabilities touched**:
  - **repo-onboarding** — template discovery precedence, the per-machine `install.sh`
    setup, and the skills restore all live inside this capability's contract
    (`onboard_repo`).
  - **spec-distribution** — the spec_version bump to 10, `CHANGELOG/010.md`, and the
    3-digit changelog-lookup fix are release-ledger mechanics owned by this capability.
- **New contracts**:
  - **Template discovery precedence (5 levels, top wins)**: `--from=<path>` →
    `$FEATURE_DRIVEN_DESIGN_HOME` → `~/.feature-driven-design/` (the convention) →
    `$SPEC_DRIVEN_DESIGN_HOME` (legacy, still honoured) → `~/.spec-driven-design/`
    (legacy, still honoured). Documented identically in `onboard_repo.md` and
    `SPEC.md` §5/§6.1/§6.5/§10.
  - **3-digit changelog lookup**: upgrade reads `CHANGELOG/<NNN>.md` per version, `NNN`
    = the version zero-padded to three digits (`printf '%03d' 10` → `010`), matching
    `CHANGELOG/Agent.md`'s convention. Replaces the old `00{N}.md` construction that
    would have produced `0010.md` at v10.
  - **`install.sh` (new, template-only, never copied into adopters)**: idempotent,
    `--dry-run`-capable, symlinks `${FEATURE_DRIVEN_DESIGN_HOME:-~/.feature-driven-design}`
    to the repo's own directory and symlinks the six command files into
    `${CLAUDE_COMMANDS_DIR:-~/.claude/commands}`, moving any pre-existing non-symlink
    file into a timestamped sibling backup directory rather than overwriting it.
  - **`spec_version: 10`** — the release this whole feature ships as.
- **Diagrams**:

```mermaid
flowchart TD
  A["onboard_repo invoked<br/>optional --from=&lt;path&gt;"] --> B{--from given?}
  B -- yes --> R[Use that path]
  B -- no --> C{$FEATURE_DRIVEN_DESIGN_HOME set?}
  C -- yes --> R
  C -- no --> D{~/.feature-driven-design exists?}
  D -- yes --> R
  D -- no --> E{$SPEC_DRIVEN_DESIGN_HOME set? legacy}
  E -- yes --> R
  E -- no --> F{~/.spec-driven-design exists? legacy}
  F -- yes --> R
  F -- no --> G[Fail: no template repo found,<br/>list every candidate checked]
  R --> H{Path contains .agent/SPEC.md?}
  H -- yes --> I[Resolved template repo]
  H -- no --> G
```

## Task breakdown

- `01-restore-skills` — blocked_by: none. `git restore` the two accidentally-deleted
  skill files.
- `02-template-home-rename` — blocked_by: none. Rewrite the 5-level precedence and
  every `spec-driven-design` mention in `onboard_repo.md`, `SPEC.md`, `README.md`.
- `03-changelog-3-digit` — blocked_by: none. Fix the upgrade step's changelog filename
  construction to 3-digit zero-padding.
- `04-install-script` — blocked_by: `02` (its messages and precedence explanation
  depend on the renamed env var/path being in place first). New `install.sh` plus README
  "Adopting it" rewrite.
- `05-release-010` — blocked_by: `01`, `02`, `03`, `04`. Bump `spec_version`, write
  `CHANGELOG/010.md`, rebuild the bundle.
- `06-verify-onboarding` — blocked_by: `05`. End-to-end proof: greenfield onboard,
  upgrade-from-v9, bundle round-trip, and a live check of the real machine's symlinks
  (which the supervisor installs separately, outside this feature's task graph, via
  `install.sh`).

## Risks & open engineering questions

- **Symlinking the template home to a live working copy means uncommitted WIP in this
  repo leaks into every onboard run** — an adopter can pick up a half-finished change
  that hasn't been committed yet. Accepted by the owner as the tradeoff for not
  maintaining a second `git pull`-synced clone; the README's "Adopting it" section
  states this plainly rather than hiding it.
- **Historical 0001 scripts will fail by design and are not to be edited**:
  `scripts/06-verify-consistency/01-*.sh` (expects a deleted `request.md`),
  `06-verify-consistency/03-*.sh` and `06-verify-consistency/08-*.sh` if they hardcode
  `00${N}`-style filenames or spec_version 9. They are historical evidence of the state
  at their own release; task 05 and 06 report their (expected) failures rather than
  patching them, per `Agent.md`'s rule that `0001-bootstrap-template-repo/` is never
  edited by later features.
- **`--from` still isn't validated against a trailing slash or `~` expansion
  edge case** — deferred to first-task investigation in `02` if it turns out to matter;
  not called out as a blocker because the existing behavior (shell-expands `~` before
  the command sees it) already covers the common case.

## Validation strategy

The feature is done when: `install.sh` idempotently sets up a fresh sandboxed `$HOME`
(`scripts/04-install-script/`); the release-10 bundle rebuild is byte-identical to a
fresh build from a clean checkout and embeds 24 files (`scripts/05-release-010/`); and a
greenfield `onboard_repo` run against this repo, plus an upgrade run from a v9 skeleton,
both complete with the exact expected counts and no unknown-file rejections
(`scripts/06-verify-onboarding/`), including one run performed by an agent literally
following `~/.claude/commands/onboard_repo.md` rather than a script. Each task's
`scripts/<id>-<slug>/` folder holds the re-runnable proof; `reports/06-verify-onboarding.md`
carries the narrative and the agent-level transcript summary.
