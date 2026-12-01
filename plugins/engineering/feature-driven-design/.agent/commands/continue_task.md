# Command: `continue_task`

`<plugin root>` is the folder two levels above the one holding this file (this file is
`<plugin root>/.agent/commands/continue_task.md`).

Pick up the next task and execute it. The task's **source of truth is its JSON file**
(`tasks/NN-<slug>.json`); this command mutates that JSON, then regenerates the three
projections (`Tasks.md`, the feature's `tasks.json`, and the repo-wide
`.agent/board.json`).

## Contract

| Field | Value |
|---|---|
| **Inputs** | optional task ref (`0003-payments/02`, `02`, or the slug); else latest-by-number heuristic; else interactive ask; optional `--auto`, `--manual` |
| **Outputs** | `tasks/NN-<slug>.json` field changes (`status`, `started_at`, `completed_at`, `failed_attempts[]`, `why_stuck`, `why_abandoned`, and refinements to `description`/`deliverable`/`validation` when the spec needs updating); code changes under `src/`; regenerated `Tasks.md`, `tasks.json`, and `.agent/board.json`; `scripts/NN-<slug>/*.sh` when runtime behavior was manually exercised; `perf/*.md` when performance was measured; `reports/NN-<slug>.md` when the work warrants a write-up; `Decisions.md` entries in auto mode; `.agent/issues/*.md` for problems found outside the task |
| **Idempotent** | **Yes** — running on an `in_progress` task continues it; running on a `done` task is a no-op |
| **Pre-conditions** | Feature folder exists with at least one task JSON file |
| **Post-conditions** | Task status advanced; projections regenerated; next agent can pick up |
| **Failure modes** | Refuses to enter `in_progress` if any `blocked_by` task isn't `done` or `review`. Refuses if the task JSON is missing or fails `task.schema.json` validation. Refuses if the feature's `Engineering.md` is still `status: draft`, in manual mode. |

## Mode

When the user invokes this command, first ask whether to run in auto or manual mode, and
wait for the answer. Skip the question if a flag or the `mode` config key
(`<plugin root>/.agent/skills/config.md`) gave the mode, or an auto run is already going. Offer the feature's current `mode` from `Engineering.md` as the default, and store
the answer there.

**Auto** follows `<plugin root>/.agent/skills/auto-mode.md`: the steps below still apply, Opus at high
effort makes every decision, and the agent moves on to the next task by itself until the
feature is done. **Manual** runs one task and stops.

## Task resolution precedence

1. **Explicit user argument.** `continue_task 0003-payments/02` jumps directly. A bare
   `continue_task 02` resolves within the latest feature folder.
2. **Latest by number.** When no argument: highest `0NNN-*` feature folder that has tasks;
   within it, the highest `NN` task whose status is `in_progress`. If none, take the lowest
   `todo` task whose `blocked_by` is empty or fully cleared.
3. **Interactive ask.** When ambiguous (e.g., multiple `in_progress` tasks, no clear
   default), the agent prompts the user with the candidates.

**Config first.** Before step 1, read the saved `.agent/config.yml` fresh, as
`<plugin root>/.agent/skills/config.md` says, and obey it for this whole operation. Never read the
`.agent/config.draft.yml` draft.

## Behavior (step-by-step)

1. **Resolve** the task per the precedence above. Read its JSON; validate against
   `<plugin root>/.agent/features/templates/task.schema.json`. If invalid, refuse and report which
   field is wrong.
2. **Regenerate projections** from current task JSON (fresh views before we read):
   the feature's `Tasks.md` and `tasks.json`, and `.agent/board.json`.
3. **Check blockers.** If `status` is `todo` or `blocked` and any id in `blocked_by`
   is not `done`/`review`, refuse — output the list of unfinished blockers.
4. **Transition** `status` → `in_progress`. Set `started_at` to today's ISO date if
   null. Write the task JSON.
5. **Read context** — the feature's `PRD.md` and `Engineering.md`, then the task's
   `description`, `deliverable`, `validation`, `dependencies`, and any prior
   `failed_attempts[]`. For a UI task, read `Design.md` and open its mockups: they are the
   target. In auto mode, read `Decisions.md`. Read any `docs/capabilities/<name>.md` for
   capabilities in the parent feature's `touches:`, if those docs exist: their `## Rules`
   must still hold after the task. For a UI task, read `docs/design-rules.md` when it
   exists.
6. **Execute.** Write code. When it relies on an API, option or behaviour of a dependency
   you are unsure of at the version the repo installs, or an error you do not recognise
   comes back, check it as `<plugin root>/.agent/skills/research.md` says before the next attempt. A
   problem you find that the task can be delivered without (a bug elsewhere, a failing
   test that is not yours, a wrong doc, debt) is not fixed and not investigated: park it
   as `<plugin root>/.agent/skills/park-issue.md` says and return to the task. Run
   the tests for the change's blast radius, not the full
   suite: map what the changed code touches beyond its own files (callers, consumers,
   modules it calls, shared state) and run those tests; run the full suite once, before
   done, only when the change reaches shared code. The task-validation skill's "Scope
   the test run" section is the rule. An `expensive` check runs only this task's own
   scenarios, and runs as a background job you wait on once, never in a polling loop.
   Follow the **task-validation skill**
   (`<plugin root>/.agent/skills/task-validation/SKILL.md`) for the execution protocol: capture a
   timestamp anchor and run the task's own scenarios *before* your first edit (the
   baseline that proves the checks discriminate), implement, then run the same sequence again and
   read logs only within the new window — via the docker-logs skill's two-snapshot
   workflow where containers are involved. Drive UI checks in a real browser and
   correlate with server logs. Capture actual output as evidence — never "checked ✓".
   If during execution the `description`, `deliverable`, or `validation` needs
   refinement, **update those fields directly** in the JSON — the task should read like
   a precise spec, not a journal. (There is no free-form notes field; refine the spec
   fields or record dead ends in `failed_attempts`.)
7. **Capture the evidence in the feature's subfolders.**
   - **`scripts/<task-id>-<task-slug>/<NN>-<check-slug>.sh`** — if executing this task
     involved manually exercising real runtime behavior (curl'd an endpoint, ran a
     migration, queried the DB, drove a CLI), write each distinct check as a script per
     the conventions in `<plugin root>/.agent/SPEC.md` §4, starting from `<plugin root>/.agent/features/templates/SCRIPT.sh`. Skip
     if the task had no runtime surface (pure refactor, type-only change). Multiple
     scripts per task are normal.
   - **`perf/baseline.md` / `perf/after.md`** — if the task measured performance, record
     the commands, their raw output, the git SHA measured, and the dataset counts.
     Baseline goes in *before* the feature's code changes; a baseline captured after the
     fact is worthless. Start from `<plugin root>/.agent/features/templates/PERF.md`.
   - **`reports/<task-id>-<task-slug>.md`** — if the work has a story the task JSON
     shouldn't carry (what changed file by file, validation evidence, tooling drift and
     workarounds), write it up. Start from `<plugin root>/.agent/features/templates/REPORT.md`. List the run time of
     every `slow` or `expensive` check you ran, failed runs included.
8. **Decide the outcome.** Read `validation.mode`:
   - **`"automatable"`** (every check in `validation.checks` is a runnable
     command/test/browser sequence the agent can run and self-judge):
     - Run them.
     - All pass → `status` → `done`; set `completed_at`. The agent self-reviewed; no
       human pause needed.
     - Any fail → append a `failed_attempts` entry (`{date, tag, tried,
       failed_because, lesson, next_agent?}`). Try a **different** approach. Repeat.
     - After **3 distinct failed approaches** → `status` → `review`; set `why_stuck`
       to explain what went wrong and what input is needed. The cap is a soft default —
       pause earlier if you recognize you're genuinely stuck.
   - **`"human"`** (any check needs human judgment — "review the UI", "confirm the
     copy"):
     - `status` → `review` directly; pause. The human approves → `done`, sends back for
       rework → `in_progress`, or abandons → `abandoned`.
   - **In doubt**: default to `review`. One extra pause beats a missed human gate.
   - **Auto mode** has no human pause: `<plugin root>/.agent/skills/auto-mode.md` says who judges.
9. **On full abandonment** (the entire task is dead, not just one approach):
   - Append a `failed_attempts` entry as above.
   - Set `why_abandoned` to a non-empty string.
   - `status` → `abandoned`.
10. **Regenerate projections** (`Tasks.md`, `tasks.json`, `.agent/board.json`) so all
    views reflect the new state.
11. **Commit.** When `git.commit` is `per_task` and the task is `done`, commit as
    `<plugin root>/.agent/skills/config.md` says. Otherwise commit nothing.
12. **Print** a one-line summary of what was done, then one line per issue parked.

## Projection regeneration (steps 2 and 10)

The task JSON files are canonical. Each regeneration is a pure function of them:

- **`<feature>/Tasks.md`** — the human-readable table (per `<plugin root>/.agent/features/templates/TASKS.md`), with
  the do-not-edit header and a fresh `Last generated` timestamp.
- **`<feature>/tasks.json`** — the per-feature machine feed: `{generated: true,
  generated_at, tasks: [<this feature's task objects>]}`.
- **`.agent/board.json`** — the repo-wide rollup (per `<plugin root>/.agent/features/templates/board.schema.json`):
  every feature with its `prd_status`/`design_status`/paths and its full `tasks` array.
  Re-derived across **all** `features/0NNN-*`, not just the current one.

## Invocation examples

```
continue_task                          # resolve via precedence
continue_task 02                       # task 02 in the latest feature
continue_task 0003-payments/02         # specific task in a specific feature
continue_task --feature=0003-payments  # latest task in a specific feature
```

## Hard rules (repeated for emphasis)

- **Never edit a projection by hand** (`Tasks.md`, `tasks.json`, `board.json`). They
  are regenerated from the task JSON; edits are blown away.
- The per-task JSON `status` field is the single source of truth.
- Never silently skip a `blocked_by` check.
- Never abandon a task without writing a `failed_attempts` entry. The next agent needs
  the lesson.
- Never fix or investigate a problem the task can be delivered without. Park it in
  `.agent/issues/` (`<plugin root>/.agent/skills/park-issue.md`); a problem named only in the summary is lost.
- Never mark a task `done` on grep evidence. A text match proves someone typed
  something; it never proves the deliverable works. See the task-validation skill.
- Never claim a performance win without `perf/baseline.md` and `perf/after.md` measured
  with the same instruments on the same dataset.

