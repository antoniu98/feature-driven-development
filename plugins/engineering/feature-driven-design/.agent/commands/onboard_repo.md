# Command: `onboard_repo`

Set a target repository up for Feature-Driven-Design, or upgrade one, and, when the target
is an existing codebase, **fill its knowledge files in the same run** by performing
`enrich_repo`'s first pass (step 7). It is the only onboarding entry point: `enrich_repo`
is the internal contract step 7 follows, and `--refresh` replaces running it on its own.

**The process lives in the plugin; the repo holds data.** The spec, the command
contracts, the process skills and the feature templates are read from
`<plugin root>/.agent/` by every command, so they are never copied into a repo, and a
plugin update reaches every repo at once. This command seeds the repo's own files once,
writes the stamp `.agent/fddd.yml`, and removes the process copies that releases before
26 left behind (step 4).

A repo needs this command again only when a release says **Repo migration: required**
in its `CHANGELOG/` entry. The other commands stop and name it when that is the case
(`<plugin root>/.agent/skills/config.md`, "Version check").

`<plugin root>` is the folder two levels above the one holding this file (this file is
`<plugin root>/.agent/commands/onboard_repo.md`).

---

## Contract

| Field | Value |
|---|---|
| **Inputs** | `--target=<repo-path>` (default: CWD), `--no-enrich` (skip step 7), `--refresh` (step 7 also proposes updates to filled knowledge files) |
| **Outputs** | The seeds below written once to their destination paths, `.agent/features/.gitignore`, and `.agent/fddd.yml` with `data_version` set to the plugin's `min_data_version` (the newest data shape). On an upgrade from before release 17, the knowledge files are first moved from `.agent/` to `docs/`. On an upgrade from before release 26, the process copies are removed once the user agrees (step 4). On a brownfield target, step 7 fills every still-unfilled knowledge file with an `enrich_repo` draft; with `--refresh` it also writes proposals for the filled ones into `proposed-changes.md`. |
| **Idempotent** | **Yes.** SEED files: MISSING → copy; EXISTS → SKIP, never diffed. `.agent/features/.gitignore`: MISSING → copy, else append only the lines it lacks. The stamp is written last, so a run that stops early is resumed by a re-run. Step 7 only writes knowledge files that still hold their seed's placeholders, so a re-run after enrichment enriches nothing. |
| **Pre-conditions** | (1) `<plugin root>/.agent/SPEC.md` exists. (2) Target is a git repo. |
| **Post-conditions** | `<target>/.agent/fddd.yml` holds `data_version: <V>`. No process copy is left in the target unless the user chose to keep it or nobody was there to answer; a re-run offers the removal again. A cold agent reading `<target>/AGENTS.md` can navigate the graph. On a brownfield target (unless `--no-enrich`), the knowledge files hold sourced drafts instead of placeholders. |
| **Failure modes** | Plugin files not found. Target not a git repo. Target stamped by a newer fddd (step 3). A knowledge file to move whose `docs/` destination already exists (step 3). Permission denied on either side. |

---

## What gets written

Two modes, and the difference matters:

- **SEED**: the file's content is inherently per-repo. **MISSING → copy; EXISTS → SKIP
  unconditionally, without a diff or a MERGE prompt.** Seeds are starting points: once
  the adopter has written their own, the plugin's copy has nothing to say about it.
- **LINES**: a gitignore git needs inside the repo. MISSING → copy; otherwise append each
  line of the plugin's copy that the target's lacks, and never remove or reorder a line
  the target has. Mark **CREATED**, **UPDATED** (list the lines added) or **SKIPPED**.

Seeds are read from the plugin (most under `<plugin root>/.agent/templates/`, as the
table says) and written to a **different path** in the target. That indirection is what lets the template repo hold real content
in its own `AGENTS.md` and `docs/` while still shipping placeholders to adopters.

| Source (in the plugin) | Destination (in target) | Mode | Authoring rule for the adopter |
|---|---|---|---|
| `.agent/templates/AGENTS.md` | `AGENTS.md` | SEED | Root discovery shim. The adopter replaces the `## What this is` placeholder with their project's description. |
| `.agent/templates/business.md` | `docs/business.md` | SEED | The four mandatory sections (`## What this is`, `## Who uses it`, `## Capabilities`, `## What's NOT in scope`) plus the optional `## Rules`, pre-populated with placeholders. Capabilities start empty; each feature's last task and `self-improve` grow the list. |
| `.agent/templates/architecture.md` | `docs/architecture.md` | SEED | Framing sections only (System summary / Cross-cutting concerns / ADRs). Adopter fills in real content as features land. |
| `.agent/templates/glossary.md` | `docs/glossary.md` | SEED | Starts empty: product terms only, each optionally mapped to its name in code. The process terms are defined in `<plugin root>/.agent/SPEC.md` §2 and never copied here. |
| `.agent/templates/config.yml` | `.agent/config.yml` | SEED | Preferences (`mode`, `git.*`, `validation.*`, `agents.*`), every key commented with its default. Never overwritten, so on an upgrade list the keys of the plugin's copy that the adopter's lacks and tell the user; change no value. |
| `.agent/proposed-changes.md` | `.agent/proposed-changes.md` | SEED | An empty YAML list (`proposals: []`) with the schema-documenting comment block. |
| `.agent/features/.gitignore` | `.agent/features/.gitignore` | LINES | Keeps a feature's evidence local; see `<plugin root>/.agent/features/Agent.md` "Commit scope". |

Only these three files under `docs/` are seeded. The spec's other knowledge files,
`docs/capabilities/` and `docs/design-rules.md`, are created later, by features. Every
other file under `docs/` is the adopter's own and is never read as a seed target, diffed,
moved or written. Nothing else is copied: the process stays in the plugin.

Every file under the target's `.agent/` that is not in this table, not a feature folder
(`features/0NNN-*/`), not `fddd.yml`, `board.json`, `issues/`, `config.local.yml` or
`config.draft.yml`, and not one of the process copies of step 4, belongs to the repo: its
own skills, agents or notes. This command never lists, moves or removes it.

---

**Config first.** Before step 1, read the saved `.agent/config.yml` fresh, as
`<plugin root>/.agent/skills/config.md` says, when it exists, and obey it for this whole
operation. Skip its version check: this command is the one that writes the stamp. Never
read the `.agent/config.draft.yml` draft.

## Behavior (step-by-step)

1. **Check the plugin.** `<plugin root>/.agent/SPEC.md` must exist; read `spec_version`
   (call it `M`) and `min_data_version` (call it `V`) from its frontmatter. If it is missing, abort: the
   plugin is broken or this session's version was cleaned up; tell the user to reinstall
   the plugin or restart the session.
2. **Verify target is a git repo** (`.git` exists at `<target>/`). If not, abort.
3. **Determine install vs upgrade.**
   - **Stamped** (`<target>/.agent/fddd.yml` exists, `data_version: D`):
     - `D > M`: the repo was set up by a newer fddd. Stop and tell the user to update the
       plugin, or to restart this session if it is already updated.
     - `V <= D <= M`: nothing to migrate; a re-run repairs missing seeds and offers step 4
       if copies remain. Note it.
     - `D < V`: an upgrade from `D`.
     - `data_version` missing or not a whole number: stop and ask the user which release
       the repo was last migrated to; use their answer as `D`. Never guess it.
   - **Legacy** (no `fddd.yml`, but `<target>/.agent/SPEC.md`, any path step 4 lists, or a
     feature folder `.agent/features/0NNN-*/` exists): onboarded before release 26, or a
     migration that stopped before its stamp. `D` is `spec_version` in the frontmatter of
     the target's `.agent/SPEC.md`; when that file is gone, ask the user which release
     the repo was on and use the answer. Never guess it. An upgrade from `D`.
   - **Fresh** (none of these): a first adoption. Skip to step 5.

   For an upgrade, read `<plugin root>/CHANGELOG/<NNN>.md` for each version from `D+1` to
   `M`, where `<NNN>` is that version zero-padded to three digits (`printf '%03d' 10` →
   `010`), per `<plugin root>/CHANGELOG/Agent.md`. Releases older than 008 have no entry
   file; 008.md's Summary covers them. Surface each entry's **Summary** and **Migration**
   section to the user up front, and apply every Migration step an entry marks
   **Repo migration: required** in this run, in version order. Entries before 26 say
   "accept the MERGE prompts": those files are process copies, so step 4 removes them
   instead, and their content needs nothing more.

   **Move the knowledge files (upgrade from `D < 17` only).** Before release 17 the
   knowledge files lived in `.agent/`. Move each one that exists to its new home:

   | From | To |
   |---|---|
   | `.agent/Business.md` | `docs/business.md` |
   | `.agent/Architecture.md` | `docs/architecture.md` |
   | `.agent/Vocabulary.md` | `docs/glossary.md` |
   | `.agent/topics/<name>.md` (each) | `docs/capabilities/<name>.md` |

   First check every destination. If any already exists, **abort before moving or
   copying anything**: list the clashing pairs and tell the user to merge each pair by
   hand into the `docs/` file, delete the `.agent/` one, and re-run. Never overwrite a
   file under `docs/`. With no clash, move each file with `git mv <from> <to>` (create
   `docs/` and `docs/capabilities/` first), or plain `mv` when the source is untracked,
   so its history follows it. Then remove `.agent/topics/` if it is now empty. A move is
   not a deletion: the content is unchanged.

   Then fix the paths the move broke, and nothing else, in the moved files only:
   - links `](topics/` → `](capabilities/`;
   - the text `.agent/Business.md` → `docs/business.md`, `.agent/Architecture.md` →
     `docs/architecture.md`, `.agent/Vocabulary.md` → `docs/glossary.md`,
     `.agent/topics/` → `docs/capabilities/`.

   Bare mentions (`Business.md`, `Vocabulary.md`, `topics/` without `.agent/`) are prose
   and stay as they are. Do not edit root `AGENTS.md`: it is the adopter's. In the summary
   (step 8), list every line of root `AGENTS.md` and of the moved files that still names
   `Business.md`, `Architecture.md`, `Vocabulary.md` or `topics/`, so the user can update
   them, and tell the user to commit the move: `git log --follow` traces a moved file's
   history only once the rename is committed.
4. **Remove the process copies (whenever any path below exists).** Before release 26 this command
   copied the process into the repo; a copy left there is an old version an agent may
   follow. List each of these paths that exists in the target (every process file any
   release copied, retired ones included):

   - `.agent/SPEC.md`
   - `.agent/Agent.md`
   - `.agent/commands/onboard_repo.md`
   - `.agent/commands/onboard_repo_complete.md`
   - `.agent/commands/enrich_repo.md`
   - `.agent/commands/to-engineering.md`
   - `.agent/commands/continue_task.md`
   - `.agent/commands/chat_to_prd.md`
   - `.agent/commands/prd_to_feature.md`
   - `.agent/features/Agent.md`
   - `.agent/features/templates/DESIGN.md`
   - `.agent/features/templates/ENGINEERING.md`
   - `.agent/features/templates/DECISIONS.md`
   - `.agent/features/templates/TASKS.md`
   - `.agent/features/templates/TASK.json`
   - `.agent/features/templates/SCRIPT.sh`
   - `.agent/features/templates/PERF.md`
   - `.agent/features/templates/REPORT.md`
   - `.agent/features/templates/PRD.md`
   - `.agent/features/templates/task.schema.json`
   - `.agent/features/templates/board.schema.json`
   - `.agent/skills/self-improve.md`
   - `.agent/skills/auto-mode.md`
   - `.agent/skills/config.md`
   - `.agent/skills/research.md`
   - `.agent/skills/park-issue.md`
   - `.agent/skills/task-validation/SKILL.md`

   Sort each into one of two groups: **in git, unchanged** (`git ls-files --error-unmatch
   <path>` succeeds and `git status --porcelain -- <path>` prints nothing), or **not
   safely in git** (untracked, ignored, or with uncommitted changes). Then ask at most two
   questions, and wait for each answer:
   1. Show the list, split into those two groups, under this line: "These are old copies
      of the fddd process. Every command now reads the process from the plugin, so no
      command reads these. Remove them all, or name the ones to keep."
   2. Only when the answer removes files of the second group, say exactly: "Git keeps no
      copy of the untracked files or of the uncommitted changes above. Once removed they
      cannot be recovered. Remove them?" and remove them only on a clear yes.

   - **In git, unchanged**: `git rm -q -- <paths>`, one command with literal paths. Git
     keeps their history, and the removal lands in the user's next commit. Never commit.
   - **Not safely in git**, after the yes to question 2: tracked files with changes with
     `git rm -q -f -- <paths>`, untracked or ignored ones with `rm -- <paths>`. Never use
     `-f` anywhere else.
   - If a removal command fails, stop: write no stamp, and report what failed and what was
     already removed. A re-run picks up from there.
   - A path the user keeps stays where it is; the summary says no command reads it.
   - In a run with no one to answer, remove nothing and list the paths in the summary; a
     later run offers them again.

   Then `rmdir` each of `.agent/commands/`, `.agent/features/templates/`,
   `.agent/skills/task-validation/` and `.agent/skills/` that still exists and is empty
   (`git rm` may already have removed it).
   Never remove anything else. Do not edit root `AGENTS.md`: it is the adopter's. In the
   summary, list its lines that link a removed path, so the user can point them at the
   plugin (the current seed, `<plugin root>/.agent/templates/AGENTS.md`, shows the wording).
5. **Write the files in the table above**, in its order:
   - Read `<plugin root>/<source-path>`.
   - If `<target>/<destination-path>` does not exist → create parent directories,
     write the file. Mark as **CREATED**.
   - If it exists and the mode is **SEED** → mark as **SEEDED-SKIP** and move on. Do not
     diff it. Its content is the adopter's, by design. For `.agent/config.yml` on an
     upgrade, list for the summary the keys the plugin's copy has and the target's lacks
     (their defaults apply); change no value.
   - On an upgrade, a `.agent/config.yml` this step **CREATES** brings every default into
     effect at once: say so in the summary, naming the `git.*` and `self_review.*` defaults.
   - The **LINES** file follows its own rule above.

   **How to copy.** Write every plugin file by streaming it, never by retyping its
   contents: `cat "<plugin root>/<source-path>" > "<target>/<destination-path>"`. Do not
   use `cp`: Claude Code treats the files of an installed plugin as protected and refuses
   `cp` out of them, while reading them is always allowed. Use one command per file with
   literal paths (no shell variables or loops), so the harness can check each one.
   After the files, make sure `<target>/.gitignore` contains the lines
   `.agent/config.local.yml` and `.agent/config.draft.yml`; append whichever is missing
   (creating the file if needed).
5b. **Evidence already tracked (upgrade only).** `.agent/features/.gitignore` stops new
   evidence being committed, but files git already tracks stay tracked. Run
   `git ls-files '.agent/features/*/scripts' '.agent/features/*/perf' '.agent/features/*/reports' '.agent/features/*/validation' '.agent/features/*/Validation.md' '.agent/features/*/tasks.json'`.
   If it lists anything, print the list and this command for the user to run, and ask. Never run
   it, and never commit: `git rm -r --cached -- <listed paths>`. The files stay on disk; the
   removal lands in the user's next commit.
6. **Write the stamp** with the Write tool, last of all the file changes, so a run that
   stops before it is resumed by a re-run: `<target>/.agent/fddd.yml`, exactly

   ```yaml
   # Written by onboard_repo; do not edit. The shape of this repo's Feature-Driven-Design
   # data. The process itself lives in the fddd plugin.
   data_version: <V>
   ```

   `V` is the plugin's `min_data_version`, not its `spec_version`: the stamp moves only
   when the data's shape does, so a session on any release from `V` up keeps working.

   On a legacy upgrade the stamp replaces `.agent/SPEC.md` as the repo's version record.
7. **Fill the knowledge files (brownfield only).** Skip this step entirely if
   `--no-enrich` is set. Otherwise apply two tests:
   - **Brownfield?** List the target's files with
     `git ls-files --cached --others --exclude-standard`, run from the target's root
     (with `--target`, `git -C <target> ls-files …`). The target is
     brownfield if any path falls outside `.agent/`, `AGENTS.md`, the spec's knowledge
     files (`docs/business.md`, `docs/architecture.md`, `docs/glossary.md`,
     `docs/capabilities/`, `docs/design-rules.md`), `.gitignore`, `.gitattributes` and
     `LICENSE*` — a README, a manifest, other `docs/` files, source code: evidence
     `enrich_repo` can read.
   - **Unfilled?** A knowledge file is *unfilled* while it still holds a placeholder
     from its seed in `<plugin root>/.agent/templates/`, whatever else has changed in it
     (an earlier onboarding, an older seed, an editor's line endings):
     - `docs/business.md` — contains `<ONE-TO-TWO PARAGRAPHS`, `<persona>`,
       `<explicit non-capability`, or `_(none yet` under `## Capabilities`.
     - `docs/architecture.md` — contains `_(REPLACE:` or `_(Empty until`.
     - `docs/glossary.md` — contains `_(none yet`, or every term under `## Terms` is a
       Feature-Driven-Design process term (one `<plugin root>/.agent/SPEC.md` §2 defines, or the name
       of a spec file, command or status — what a pre-release-17 seed shipped): no
       product term yet.
     - Root `AGENTS.md` — contains `<ONE OR TWO LINES`.

     A file with none of these is *filled*: it belongs to the adopter.

   If the target is brownfield **and** at least one knowledge file is unfilled, read
   `<plugin root>/.agent/commands/enrich_repo.md` in full and perform its first-run
   behavior now — its steps 2–10, with every one of its guardrails — against `<target>`.
   Give it the depth of a standalone run; seeding the files first is no reason to
   shorten it. Narrow it in two ways:
   - **Write only the unfilled knowledge files, and keep what the adopter wrote.** Each
     placeholder is replaced with a sourced draft; any line that is not a placeholder
     stays as it is. `docs/glossary.md` keeps its existing terms and gains the repo's
     product terms in alphabetical order. Filled files stay byte-for-byte as they are.
   - **Root `AGENTS.md`:** if it is unfilled, replace its `## What this is` placeholder
     with a sourced description of the project and keep the rest. If it is filled,
     apply `enrich_repo`'s step 8 instead (inject the sentinel-marked nav block; never
     rewrite the adopter's text).

   With `--refresh` on a brownfield target, also perform `enrich_repo`'s `--refresh`
   behavior on the filled knowledge files: propose deltas into `proposed-changes.md`,
   never edit those files.

   Otherwise skip, and record why for the summary: `--no-enrich` was given; the target
   is greenfield (nothing to read yet — re-run `onboard_repo` once there is code or
   docs); or every knowledge file is filled (re-run with `--refresh` for proposed
   updates).
8. **Summary.** Print counts: created / updated / skipped (with paths), the version
   transition (`D → V`, or "fresh install at V"), the process copies removed and kept
   (step 4), and the step 7 outcome — which knowledge files were drafted, how many
   capabilities, which sources were used, how many refresh proposals were written, or
   the skip reason. Tell the user:
   - **If step 7 drafted files:** review them — each carries a DRAFT banner and a
     `## Sources` footer, and `<!-- inferred, verify -->` marks low-confidence lines.
     From here on, knowledge-file upkeep flows through `self-improve` (propose-only).
   - Then start the first feature with `/to-feature` or `/to-product-enforcement`.
   - The `config.yml` keys step 5 listed, if any.
   - For an upgrade: which `CHANGELOG/` entries applied and any migration steps still
     requiring their hand — for a move in step 3, which files moved, which lines still
     name an old file or folder, and that the move needs committing; for step 4, the
     `AGENTS.md` lines that link a removed path, and that the removal needs committing.

---

## Invocation examples

```
# Default: target = CWD; an existing codebase is enriched in the same run
onboard_repo

# Seed only — leave the knowledge files as placeholders
onboard_repo --no-enrich

# Later, as the repo evolves: propose knowledge-file updates into proposed-changes.md
onboard_repo --refresh

# Onboard a different repo from the current shell
onboard_repo --target=/path/to/some/other/repo
```

---

## Hard rules

- **Never embed file contents inline in this command file.** The source of truth for
  every seed is the file itself in the plugin.
- **Never copy the process into the target.** Every command reads it from
  `<plugin root>/.agent/`; a copy in the repo is an old version waiting to be followed.
- **Never delete a file in the target**, except the process copies step 4 lists, and only
  after the user's answer. A file under `.agent/` that is not on that list is the repo's.
- **Never auto-create `docs/capabilities/` or `docs/design-rules.md`.** They're lazy.
  Features create them in the target; the only exception is step 3 moving an existing
  `.agent/topics/` there.
- **Never touch a file under `docs/` the spec does not name.** `docs/` is shared with
  the adopter's own documentation.
- **Never overwrite a filled knowledge file, or a line the adopter wrote.** Step 7 only
  replaces seed placeholders. Once `docs/business.md`, `docs/architecture.md` or
  `docs/glossary.md` holds none, it is the adopter's; drift is handled by `--refresh`,
  which only proposes.
- **Never diff a SEED against the target.** If `AGENTS.md` exists in the target, it is
  the adopter's file and the plugin has no opinion about it. Prompting to merge a
  placeholder over someone's real project description is a data-loss bug wearing a
  prompt.
- **Never copy the template's own `AGENTS.md` or `docs/`.** Those describe the template
  repo. The adopter's copies come from `.agent/templates/`.
- **Never write `.agent/fddd.yml` before steps 3 to 5b are done.** Step 7 runs after it.

---

## Why this design

**Why the process is not copied.** Copying it made every release a per-repo chore (re-run
this command, merge every changed file in every repo) and let one run mix versions: the
plugin's contracts read helper files from the repo's older copy. With one copy in the
plugin, an update reaches every repo, and a repo only migrates when its data must change
shape, which the stamp and `CHANGELOG/`'s **Repo migration** line make explicit.

**Why a stamp, not the spec's version.** Most releases change only the process. The stamp
records the shape of the repo's data, so those releases need nothing in the repo, and
the commands can tell a repo that needs migrating (`data_version` below
`min_data_version`) from a session that is older than the repo (`data_version` above its
`spec_version`).

**Why onboarding also enriches (step 7).** On an existing codebase, scaffolding alone
leaves `docs/business.md`, `docs/architecture.md` and `docs/glossary.md` as placeholders, and no
adopter wants to keep those. Extraction still differs from scaffolding — scaffolding is
mechanical and safe to re-run, extraction writes prose — so step 7 only ever replaces
seed placeholders. A re-run therefore enriches nothing, curated content is never
overwritten, and ongoing drift stays with the propose-only `--refresh`. Placeholders,
not byte-identity with the seed, decide what is unfilled: a file that merely drifted
from the seed's bytes (an older seed, a stray edit) is still empty in substance, and
skipping it left adopters with placeholders and a second command to run.
