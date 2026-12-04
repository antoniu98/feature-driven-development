# Feature-Driven-Design — template repo

The canonical template for **doc/feature-driven development**: a root `AGENTS.md` shim,
the product knowledge in `docs/` and the working process in `.agent/`, which together make any repository legible to an AI agent
(and to a human newcomer) from message #1 — what the project does, where it is in its
lifecycle, what's been built, what's next, and how to contribute correctly.

This repo is the **source of truth**, and the installed plugin is the only copy of the
process an adopting repo uses: `onboard_repo` seeds the repo's own files and copies no
process file, so a plugin update reaches every repo at once. A repo runs `onboard_repo`
again only when a release's `CHANGELOG/` entry says **Repo migration: required**.

- Canonical spec: [`.agent/SPEC.md`](.agent/SPEC.md) — currently **spec_version 29**
- Structural hub: [`.agent/Agent.md`](.agent/Agent.md)
- Release history + migrations: [`CHANGELOG/`](CHANGELOG/)
- Human-readable design rationale: [`request.md`](request.md)

## What an adopting repo ends up with

```
<repo root>
├── AGENTS.md                    # cold-start discovery shim
├── docs/                        # product knowledge (the repo's other docs stay as they are)
│   ├── business.md              # product POV + the flat ## Capabilities list + ## Rules
│   ├── architecture.md          # engineering POV: cross-cutting concerns + ADRs
│   ├── glossary.md              # domain terms, each mapped to its name in code
│   ├── design-rules.md          # lazy: app-wide design rules, promoted by a feature
│   └── capabilities/<name>.md   # lazy: one deep-dive per capability, with its rules
└── .agent/
    ├── fddd.yml                 # data_version stamp, written by onboard_repo
    ├── config.yml               # preferences (seeded once)
    ├── proposed-changes.md      # self-improve staging (propose-only)
    ├── board.json               # GENERATED repo-wide task rollup
    ├── issues/                  # lazy: problems parked outside the task at hand
    └── features/                # 0NNN-<slug>/ per feature
```

The spec, the command contracts, the process skills and the feature templates stay in the
plugin (`.agent/` here); every command reads them from the installed plugin version.

Per feature: `PRD.md` (product gate) → `Design.md` + `mockups/` when UI changes (design
gate) → `Engineering.md` (engineering gate) → `tasks/NN-<slug>.json` (the source of truth) → generated `Tasks.md` / `tasks.json` /
`board.json`, plus the lazy evidence folders `scripts/` (replayable manual checks),
`perf/` (before/after measurements) and `reports/` (per-task write-ups).

## Adopting it

In Claude Code, install the plugin once per machine:

```
/plugin marketplace add antoniu98/feature-driven-development        # or a local clone of that repo
/plugin install fddd@feature-driven-dev-marketplace
```

Its commands are `/fddd:<name>`, or just `/<name>` when no other plugin
defines the same name. Then in the repo you want to onboard:

```
onboard_repo                 # seeds the repo's files and the stamp (idempotent) and,
                             # on an existing codebase, fills the knowledge files
onboard_repo --refresh       # later: propose knowledge-file updates as the repo drifts
/to-product-enforcement      # start the first feature
```

Pass `--no-enrich` to seed only. A repo onboarded before release 26 still holds copies of
the process; every command stops there until `onboard_repo` migrates it, which lists the
copies and removes them once you agree.

When the plugin updates, a session already running keeps its version; restart it to pick
up the new one. The plugin's SessionStart note tells each session where the process files
are and whether the repo's stamp fits this version.

## The daily loop

```
/to-product-enforcement → PRD.md                  → you approve     ← product gate
/to-design           → Design.md + mockups      → you approve     ← design gate, if UI changes
to-engineering       → Engineering.md + tasks   → you approve     ← engineering gate
continue_task        → executes one task, validates it, records the evidence  (repeat)
/to-validate         → black-box scenarios + evidence → Validation.md  ← optional
/to-self-review-merge → PR review + risk score → merge, or what you must review  ← optional
/to-pickup-issue     → one parked issue: reproduce, root cause, fix, proof  ← any time
/to-simple-thing     → a fix or small change, no PRD: plan, build, check, PR, review, merge  ← any time
```

`/to-product-enforcement` and `/to-design` ship in this plugin; `/to-design` uses the
bundled `product-design` skill (`skills/product-design/`), so `/to-design` needs no other
plugin. Browser checks need the tools below.

### Browser tooling (features that change UI)

Browser checks, `/to-validate` testers and the `NN-capture-evidence` walk use
[Playwright CLI](https://playwright.dev/agent-cli/introduction) (headless, one named
session per tester) and `ffmpeg` (turns the walkthrough video into a GIF for the PR).
Install them once per machine:

```sh
npm install -g @playwright/cli@latest    # needs Node.js 20+
playwright-cli install-browser chromium  # add --with-deps on Linux
brew install ffmpeg                      # macOS; Debian/Ubuntu: sudo apt-get install ffmpeg
```

Check with `playwright-cli --version` and `ffmpeg -version`. An agent that finds either
missing asks before installing anything. The full fallback rules are in the
`task-validation` skill (`.agent/skills/task-validation/SKILL.md`, "Browser setup").

`/to-feature <rough idea>` runs the whole loop from one command, pausing at each gate in
manual mode, and always ends with `/to-validate`.

`/to-validate` checks a built feature as a black box. A strong model that never reads
the code writes scenarios from the PRD, the design and what the app did before: that
existing behaviour still works, and that the new feature works with its edge cases. A
smaller agent runs each scenario and records evidence; the author judges it. It checks
what the task checks cannot see, not what they already proved: the scenario count has a
cap per feature size, and scenarios that share a service run together.

`/to-self-review-merge` is the last stage, for a feature with an open pull request. A
reviewer that built nothing reads the diff and settles each finding with an architect and
a product owner agent. A script then scores the risk from 0 to 100 and posts the verdict
on the PR. Anything a revert does not undo (infrastructure, a data migration, secrets, the
agents' own rules) or any hole in the evidence goes to you, whatever the score, with a
short list of what needs your review. The rest merges when the score is under the
threshold. That is the default; set `self_review.merge: never` to have it only comment,
so you can compare its verdicts with yours first. It needs a pull request, so nothing
happens until `git.commit`, `git.push` and `git.pr` let a run open one. The gates and weights are in
[`skills/to-self-review-merge/references/risk-model.md`](skills/to-self-review-merge/references/risk-model.md).

During any of this an agent stays on its task. A problem it finds that the task can be
delivered without (a bug elsewhere, a failing test that is not its own, a wrong doc) is
written to `.agent/issues/` with the evidence, steps to reproduce, possible causes and
possible solutions, and left alone. `/to-pickup-issue` takes one of them later: it claims
it, reproduces it at the current commit, proves the root cause, agrees the fix with you,
fixes it, and writes the resolution into the issue file.

`/end-and-improve` is a separate, optional step you run before ending any session. It
reads the chat for corrections, friction and wasted effort and proposes ranked,
evidence-backed edits to skills, `CLAUDE.md`, memory and templates. It applies nothing
until you pick.

`/to-feature`, `to-engineering` and `continue_task` ask for manual or auto mode. In **auto mode** the agent
finishes the feature alone: Opus at high effort makes every decision, each logged in the
feature's `Decisions.md`, for the whole feature and per task, and everything is revalidated
at the end. Started from `/to-feature`, it also answers the product questions and
approves the PRD and design itself. It stays inside your permissions, and commits, pushes and opens the pull request only as the `git.*` keys in `.agent/config.yml` say (on by default). Near the end a feature's task updates the root files and, when the
feature changes UI, a last task records screenshots and a walkthrough; the PR is not opened
without them.

Two rules the whole thing rests on:

1. **The per-task JSON is the source of truth.** `Tasks.md`, `tasks.json` and
   `board.json` are generated projections — never hand-edited.
2. **Grep is never proof that code works.** Checks exercise runtime behavior; see
   [`.agent/skills/task-validation/SKILL.md`](.agent/skills/task-validation/SKILL.md).

## Releasing a spec change

Edit the source files under `.agent/`, bump `spec_version` in `.agent/SPEC.md`, add a
`CHANGELOG/00N.md` entry with a **Repo migration** line and a **Migration** section, and
bump the plugin version to `<N>.0.0` (`.claude-plugin/plugin.json` and the `fddd` entry
of the marketplace's `.claude-plugin/marketplace.json`). A release that changes the shape
of repo data also raises `min_data_version` to `N`. See `CHANGELOG/Agent.md`.

Adopters update the plugin (`/plugin update fddd@feature-driven-dev-marketplace`) and restart their
sessions. They re-run `onboard_repo` only for a release marked **Repo migration:
required**; the commands tell them when.
