# Command: `to-engineering`

`<plugin root>` is the folder two levels above the one holding this file (this file is
`<plugin root>/.agent/commands/to-engineering.md`).

Define a feature technically: turn its approved `PRD.md`, and its approved `Design.md` when
it changes UI, into `Engineering.md` and task JSON files. Asks first whether to run in auto
mode, which then builds the feature too.

## Contract

| Field | Value |
|---|---|
| **Inputs** | feature slug or path (default: highest `0NNN-*`); optional `--auto`, `--manual`, `--update` |
| **Outputs** | `Engineering.md` (`status: draft`, `mode`), `tasks/NN-<slug>.json`, generated `Tasks.md`, `tasks.json`, `.agent/board.json`. In auto mode, also `Decisions.md` and the built feature |
| **Idempotent** | **No** — refuses if `Engineering.md` exists, unless `--update` |
| **Pre-conditions** | `PRD.md` has `status: approved`. When it says `design: required`, `Design.md` has `status: approved` |
| **Post-conditions** | Manual: feature ready for human review. Auto: feature built, revalidated, decisions logged |
| **Failure modes** | PRD or Design missing or draft. An existing name in `touches:` isn't in `docs/business.md`. `Engineering.md` exists without `--update` |

**Config first.** Before step 1, read the saved `.agent/config.yml` fresh, as
`<plugin root>/.agent/skills/config.md` says, and obey it for this whole operation. Never read the
`.agent/config.draft.yml` draft.

## Behavior (step-by-step)

1. **Check the gates** above. Name what fixes a failure: `/to-product-enforcement` for a
   missing PRD, `/to-design` for a missing design, the user's approval for a draft.
2. **Ask the mode**, unless a flag or the `mode` config key (`<plugin root>/.agent/skills/config.md`) gave
   it, and wait for the answer. Then apply `git.worktree` as that skill says:
   - **Manual:** the user approves `Engineering.md` and judges tasks that need a human.
   - **Auto:** Opus at high effort makes every decision per
     `<plugin root>/.agent/skills/auto-mode.md`, the agent builds until the feature is done, revalidates
     everything, and logs each decision in `Decisions.md`.
3. **Read** `PRD.md`, `Design.md` and `mockups/`, `docs/architecture.md`, `docs/business.md`,
   `docs/glossary.md`, and any `docs/capabilities/<name>.md` for names in `touches:`. Every
   name in `touches:` must be in `docs/business.md` unless marked `new:`.
4. **Write `Engineering.md`** from `<plugin root>/.agent/features/templates/ENGINEERING.md`, with `mode`
   set. Keep it short: the agent reads the code anyway. Before settling on a library,
   framework, external API or pattern whose behaviour depends on its version, or adding a
   dependency, check it as `<plugin root>/.agent/skills/research.md` says, and cite what you checked
   where the choice is written.
5. **Write one `tasks/NN-<slug>.json` per task**, from `<plugin root>/.agent/features/templates/TASK.json`, valid against
   `task.schema.json`:
   - When the PRD says `size: small`: at most 3 tasks before the closing tasks, and the
     first run of a must-not-change suite (below) is a check in the first of them, never
     a task of its own.
   - Author `validation.checks` per `<plugin root>/.agent/skills/task-validation/SKILL.md`. Test
     commands in checks target the task's blast radius (the changed code and the modules
     it touches), never the full suite. Mark each check's cost class from the
     `## Testing` section of `docs/architecture.md`, and make each criterion's check
     select only that criterion's tests or scenarios (one tag or name per AC).
   - Every criterion marked `Verified by: agent` appears in some task's checks, prefixed
     with its AC id. `Verified by: human` criteria go in `NN-revalidate-feature`.
   - A must-not-change criterion's suite runs twice: in the first task, on unchanged code,
     and in `NN-revalidate-feature`. Put it in a task in between only when that task
     changes code the suite exercises, and name that code in the check. An `expensive`
     suite in every task re-proves the baseline at full cost and adds no evidence.
   - UI tasks name their mockup in `deliverable`. The mockup is the target.
   - If the PRD claims a performance outcome, the first task captures `perf/baseline.md`
     and a later one captures `perf/after.md`. For a timing criterion, the baseline
     records the base's spread between runs, measured the way the criterion says.
6. **Add the closing tasks**, always last, in this order:
   - `NN-revalidate-feature`, blocked by every earlier task: from a clean state, re-run
     every task's checks, the full test suite and every acceptance criterion, and compare
     UI against the mockups in a real browser. To reopen the task that owns a failure:
     set it `in_progress`, clear `completed_at`, add a `failed_attempts` entry tagged
     `revalidation`, and set this task `blocked` until it finishes. When it runs again
     after reopened tasks are fixed, it re-runs their checks, the criteria that failed
     and the `fast` and `slow` suites. An `expensive` suite runs again only when a fix
     reaches code it exercises. A timing criterion that stopped as task-validation's
     "Timing checks" says waits for that decision; it is not re-measured.
   - `NN-update-root-docs`, blocked by revalidation, `validation.mode: human`: bring
     `AGENTS.md` and the knowledge files in `docs/` in line with what the feature changed,
     no more:
     - `docs/business.md` — add `new:` capabilities, update the status, surface and
       one-liner of those in `touches:`, and any `## Rules` the feature added or changed
       across capabilities;
     - `docs/capabilities/<name>.md` — for each capability in `touches:` that has one,
       or now needs more than a one-liner: its behaviour and its `## Rules`;
     - `docs/architecture.md` — cross-cutting changes and new architectural decisions;
     - `docs/glossary.md` — the PRD's glossary terms, each with a `Code:` pointer to what
       models it;
     - `docs/design-rules.md` — promote the feature's `design-rules.md` here, merging into
       the existing file when there is one.

     Apply this feature's entries from `.agent/proposed-changes.md`. Never touch another
     file under `docs/`. This is the one place the knowledge files change.
   - `NN-capture-evidence`, blocked by `NN-update-root-docs`, only when the feature
     changes UI (`design: required`, or any task with a mockup in `deliverable`): the
     visual proof for the PR, taken from the code as it ships. In a real browser, walk
     every new or changed screen and state the PRD names, with real clicks and typing,
     as the `task-validation` skill's real-browser rules say; run its "Browser setup"
     check first. Write to
     `<feature>/evidence/`:
     - `NN-<what>.png`: a screenshot after each state change;
     - `walkthrough.gif` (or `.webm` / `.mp4`): one recording of the whole walk. A
       headless browser records video (Playwright CLI: `video-start <file>.webm` before the
       walk, `video-stop` after). GitHub shows only a GIF inline in the PR body,
       so convert a video when `ffmpeg` is installed: `ffmpeg -i walkthrough.webm -vf
       "fps=10,scale=1000:-1" walkthrough.gif`, and keep the GIF;
     - `evidence.md`: what was tested, in a few lines, with the proof below it. Exactly:

       ```markdown
       # Evidence, <feature folder name>

       <One line: which screenshots were taken fresh and which were copied from
       `validation/` (the build they came from), and that the recording is fresh.>

       Walk order:

       1. `walkthrough.gif` (new): <what the recording does, as clicks, and the end state.>
       2. `01-<what>.png` (copied from `validation/<id>-<slug>`): <the state it shows,
          quoting the visible text, value or control state that proves it.>
       ...

       Not shown: <each PRD state or screen with no frame, or "None.">
       ```

       Every file in `evidence/` is named once in backticks, with a bare file name, in
       the order the walk met it; a source path goes in the parentheses, never as the
       name. A line says what is visible, not what the screen is called ("Disabled
       Sync now and the line 'Sync opens again 3 Dec 2026'", not "the catalog page").
       Screenshots may be copied from this feature's own `validation/` runs when they
       came from the build being shipped and say so; never from an earlier build. The
       recording is always taken fresh.

     No recording tool in this session: stop the task in `review` with `why_stuck`
     saying so. Never stand screenshots in for the recording. Validation: `evidence.md`,
     at least one screenshot and one recording exist, each file `evidence.md` names
     shows what its line says, and `Not shown:` is honest about the PRD's states.
     `config.md`'s PR step checks the shape (`pr_evidence.py`) before the PR opens.
7. **Generate** `Tasks.md`, `tasks.json` and `.agent/board.json`, as `continue_task` does.
8. **Hand over.** Manual: print the path and tell the user to review it and set `status:
   approved`. Auto: follow `<plugin root>/.agent/skills/auto-mode.md` until the run ends.

## `--update`

Apply a revised PRD or Design. Tasks still in the plan keep their status and history. Tasks
no longer in it become `abandoned`, with `why_abandoned` naming the revision. New tasks are
added before the closing tasks. A UI feature whose plan has no `NN-capture-evidence` gets
it, last. Note the revision in `Engineering.md` and regenerate.
