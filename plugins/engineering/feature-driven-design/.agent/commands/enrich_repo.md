# Command: `enrich_repo`

`<plugin root>` is the folder two levels above the one holding this file (this file is
`<plugin root>/.agent/commands/enrich_repo.md`).

Read an already-onboarded repository and **populate its knowledge files with real,
extracted context** — `docs/business.md`, `docs/architecture.md`, `docs/glossary.md`, and the
capability→path map (via each capability's `Surface:` globs).

`onboard_repo` scaffolds the *structure* but writes only placeholders; on a brownfield
repo those placeholders stay empty (or, worse, describe the spec instead of the repo).
`enrich_repo` is the analytical pass that fills them from the repo's own README, the rest of `docs/`,
package graph, and any existing agent docs. This file is an **internal contract**: it has
no entry point of its own. `onboard_repo` performs it — the first pass in its step 7, on
every knowledge file that still holds seed placeholders, and the `--refresh` pass when it
is given `--refresh`.

## Contract

| Field | Value |
|---|---|
| **Inputs** | `--target=<repo>` (default CWD); `--refresh` (re-run mode: propose deltas instead of seeding) |
| **Outputs** | Draft `docs/business.md`, `docs/architecture.md`, `docs/glossary.md` (with `<!-- DRAFT — review -->` banners + Sources footers); capability bullets carry `Surface:` globs; an idempotent, sentinel-marked nav block injected into a pre-existing root `AGENTS.md` if one exists |
| **Idempotent** | **First run** seeds draft files. **Re-run** (`--refresh`) does not overwrite curated content — it writes deltas to `proposed-changes.md` (propose-only). |
| **Pre-conditions** | Repo is onboarded (`.agent/fddd.yml` present) — `onboard_repo` has just scaffolded it. Target is a git repo. |
| **Post-conditions** | Knowledge files contain real, sourced content for a human to review and approve. |
| **Failure modes** | Not onboarded. Not a git repo. Refuses to overwrite a substantial existing root `AGENTS.md` (injects a marked block instead). |

## When it runs

- **First pass** — `onboard_repo` step 7, on a brownfield repo, for every knowledge file
  that still holds seed placeholders (unless `--no-enrich`). A repo onboarded while
  greenfield gets it on the next `onboard_repo` run once it has code or docs.
- **`--refresh`** — `onboard_repo --refresh`, periodically as the repo evolves, to
  surface drift in the filled files as proposals.

## Evidence sources (highest signal first)

1. **Existing agent docs** — root `AGENTS.md`, `CLAUDE.md`, `agent.md`, `.cursor/rules`,
   `.github/copilot-instructions.md`. Human-curated; treat as primary truth, ingest and
   cite. **Never overwrite them.**
2. **README** (root + per-package) and the entire **`docs/`** tree, except the spec's own
   knowledge files (`docs/business.md`, `docs/architecture.md`, `docs/glossary.md`) —
   those are the outputs.
3. **Manifest graph** — root + workspace `package.json`, `pnpm-workspace.yaml` /
   workspace globs, `turbo.json`, `lerna.json`, `tsconfig*`, `Makefile`, CI configs.
4. **Topology** — top-level dirs and workspace globs; group packages by area
   (e.g. `platform/`, `features/`, `services/`, `apps/`, `tools/`). This grouping is
   the architecture spine and the first cut at capabilities.
5. **Code signals** — package entry points and public exports, *sampled*, only to fill
   gaps the docs leave.

## Behavior (step-by-step)

1. **Verify** the repo is onboarded and is a git repo. Else abort with guidance.
2. **Ingest existing agent docs** (source 1). Extract: commands, conventions, release
   process, gotchas. These become cited content, not paraphrase.
3. **Build the package/topology map** (sources 3–4): enumerate workspaces, group by
   area, capture each package's name + description + path. Do **not** read every
   package's source — the manifest graph is the spine.
4. **Mine README + `docs/`** (source 2) for product purpose, architecture, stack,
   conventions, and domain terms.
5. **Draft `docs/business.md`** — the four mandatory sections, plus `## Rules` when the
   evidence states an invariant that spans capabilities. Capabilities come from real
   feature packages / apps / services; each bullet gets a `Surface:` listing the
   paths/globs it owns (this is the capability→path map). Status from evidence
   (`live`/`beta`/`planned`).
6. **Draft `docs/architecture.md`** — system summary, topology (the area grouping), build
   graph, stack, cross-cutting concerns. **Cross-link** the repo's own `docs/*` rather
   than copying them; quote sparingly. Fill `## Testing` from the repo's test config,
   Makefiles, CI and READMEs: each tier's command, how to select one test, its parallel
   flag, and the resources its tests share. Write a run time only from evidence (CI
   timings, logs, a documented number). Otherwise write `unmeasured`; never guess one.
7. **Draft `docs/glossary.md`** — product terms extracted from docs/README/package
   names, in the entry shape `<plugin root>/.agent/SPEC.md` §4 defines: one line each, with a `Code:` pointer
   to the identifier that models the term when one exists, and a source pointer. No
   Feature-Driven-Design process terms.
8. **Reconcile `AGENTS.md`** — if a substantial root `AGENTS.md` already exists, leave it
   intact and inject a single sentinel-marked block
   (`<!-- SDD:NAV start -->…<!-- SDD:NAV end -->`) that points to `docs/` and `.agent/` (re-running
   replaces only that block). If none exists, write the standard discovery shim.
9. **Stamp drafts** — each generated file gets a `<!-- DRAFT — review and edit; seeded
   by enrich_repo on <date> -->` banner and a `## Sources` footer listing the evidence
   files. Low-confidence lines marked `<!-- inferred, verify -->`.
10. **Print** a summary (files seeded, capability count, sources used) and tell the
    human: review/approve the drafts; from here, ongoing changes flow through
    `self-improve` (propose-only).

### `--refresh` (re-run) behavior

Do not overwrite curated knowledge files. Re-derive from current evidence, diff against
existing content, and write each change as a `proposed-changes.md` entry (file, section,
edit, rationale, source). The human applies. This keeps enrichment honest as the repo
drifts without clobbering human edits.

## Guardrails (anti-hallucination — non-negotiable)

- **Cite every claim.** Each section ends with the evidence files it came from. If
  nothing supports a claim, don't write it.
- **No invented capabilities.** A capability must map to a real package, directory, or
  documented feature.
- **Quote over paraphrase** for conventions/rules pulled from existing agent docs.
- **Mark uncertainty** with `<!-- inferred, verify -->`.
- **Respect scale.** Read manifests + docs + existing agent files fully; *sample*
  package READMEs; cap source reading. Never attempt to read an entire large monorepo.

## Capability bullet shape (carries the path map)

```
- **content-templates** — Author and manage reusable content templates. *Status: live.
  Surface: `features/content-templates/**`, `platform/template-engine/**`.*
```
The `Surface:` globs are the capability→code index — the thing a cold agent needs to
find where a capability lives without grepping the whole tree.

## What it does NOT do

- Does not touch `src/` or restructure code.
- Does not overwrite a pre-existing root `AGENTS.md`, `CLAUDE.md`, or `agent.md`.
- Does not auto-apply on `--refresh` — re-runs are propose-only.
- Does not replace `self-improve` — it seeds the baseline; `self-improve` maintains it.

