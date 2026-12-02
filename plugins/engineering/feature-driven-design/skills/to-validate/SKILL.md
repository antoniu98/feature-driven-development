---
name: to-validate
manual_only: true
disable-model-invocation: true
argument-hint: "[<0NNN-slug>] [--auto | --manual]"
description: "MANUAL INVOCATION ONLY. Do not load or use this skill unless the user explicitly types the slash command /to-validate or names this skill by name. Never trigger it automatically from a request to test, check or verify something. When explicitly invoked, it validates a built Feature-Driven-Design feature as a black box: a strong model that never reads the code writes test scenarios from the PRD, the design and what the app already did, covering both regressions in existing behaviour and the new feature with its edge cases; a smaller agent runs each scenario for real and records evidence; the scenario author then judges the evidence and writes Validation.md."
---

# `to-validate`

An independent check of a built feature. The agents that wrote the code also wrote its
checks, so they share its blind spots. Here the scenarios come from someone who has
only seen what the feature should do and what the app did before.

**Invocation:** on demand only, via `/to-validate`. If you are reading this without the
user having explicitly asked for it, stop and handle their request normally.

User arguments (may be empty): $ARGUMENTS

## Who does what

| Role | Default agent | Reads | Writes |
|---|---|---|---|
| Orchestrator | this session | this file, `tasks/*.json`, the last `NN-revalidate-feature` report, `Decisions.md` (only to build the size tier and the already-verified ids) | nothing but the briefs |
| Author | opus, high effort (`agents.validate_author`) | `${CLAUDE_SKILL_DIR}/references/author.md` | `validation/Scenarios.md`, `Validation.md` |
| Tester, one per scenario | sonnet, medium effort (`agents.validate_tester`) | `${CLAUDE_SKILL_DIR}/references/tester.md` | `validation/<id>-<slug>/` |

The user's words in the invocation override the default agents. Paths below are in the
feature folder, `.agent/features/0NNN-<slug>/`, in the target repo.

The author and the testers (not the orchestrator, see §2) never read source code, tests, `Engineering.md`, `tasks/`,
`Decisions.md`, `reports/`, `scripts/` or git history. Nothing enforces this but the
brief, so each of them ends its report with the list of files it read. A file from that
list that is off limits voids the work: start that agent again.

**Config first.** Before step 1, read the saved `.agent/config.yml` fresh, as
`<plugin root>/.agent/skills/config.md` says (the plugin root is `${CLAUDE_SKILL_DIR}/../..`), and obey it. Read it again at the start of every phase and task of a run. Never read the
`.agent/config.draft.yml` draft.

## 1. Check the gate

1. Resolve the feature folder: the argument, else the highest `.agent/features/0NNN-*`.
2. Refuse unless `PRD.md` has `status: approved`.
3. Read the PRD's `Verification environment`. It must name a local or test environment:
   how to run the app, seed data, test accounts, the base URL. Testers change data, so
   refuse to run against anything else. If the section is missing or names production,
   ask the user in manual mode; in auto mode this is a hard blocker.
4. Start the app as that section says, if it is not running.
5. Ask the mode, unless a flag or the `mode` config key (`<plugin root>/.agent/skills/config.md`, in the
   plugin root) gave it: **manual** shows you the scenario list before
   anything runs; **auto** runs straight through.

## 2. Scenarios

Work out which capabilities the feature touched: the names in the PRD's `touches:`,
plus any capability in `docs/business.md` that covers a file the feature changed.
Pass the author the names only, never paths or code.

Two more inputs, which only the orchestrator builds, because the author must not read
`tasks/` or `reports/`:

- **Size tier.** `small`: PRD says `size: small`, or at most 3 tasks and no new storage
  or auth. `large`: more than 8 tasks, or the PRD touches more than 3 capabilities.
  `medium`: everything else. A new data store or anything auth-adjacent is never below
  `medium`. Pass the tier word only.
- **Already verified.** Read `tasks/*.json` and the last `reports/NN-revalidate-feature*`.
  List an AC id only when both hold: a task's `validation.checks` names it **and asserts
  every observable thing the AC's wording names** (compare the AC text with the check
  text; a partial check keeps the id off the list), and it passed in that last
  revalidation. Also put a screen's ACs back off the list when `Decisions.md` logs an
  accepted difference from its mockup, and pass those under "Re-test". Pass ids only,
  never check text, task names or paths. No tasks or no revalidation report: "none".

Spawn the author with: the path to `author.md`, the feature folder, the capability
names, the size tier, the already-verified ids, any re-test ids, and the task "write
the scenarios". It writes `validation/Scenarios.md`.

Manual mode: show the user the path, the scenario count per group, and the coverage
gaps the author listed. Add, cut or correct what they ask, through the author. Go on
when they say so.

Settle two lists from `Scenarios.md` before anything runs, in one message. Each item is
in plain words: what it does or what differs, where, and why it matters. Never only a
scenario id.

- **`## Needs approval`**: the steps a harness may block or that change more than the
  seed data. One answer covers every round of this validation. Don't ask again for a
  step already approved.
- **`## Differences to decide`**: kinds of difference from the base that no document
  rules on. The user rules on each kind. The author writes each ruling into the
  scenarios' `Expected`, with its source and date.

Auto mode: the decider settles both, as `<plugin root>/.agent/skills/auto-mode.md` says, and logs
each in `Decisions.md`. It approves only steps that act on the throwaway local copies
the `Verification environment` names. In either mode, a step that is not approved is
not run, and its scenario is inconclusive with that reason.

## 3. Run

One tester per scenario (one per env group). Give it: the path to `tester.md`, the scenario's own text copied
from `Scenarios.md`, the `Verification environment`, and its evidence folder
`validation/<id>-<slug>/`. A browser scenario also gets the browser to use: with
Playwright CLI, the command (`playwright-cli` or `npx playwright cli`) and its session
name `<id>`. Nothing else: no PRD, no other scenarios.

Before any browser scenario runs, check the browser tooling once, as
`<plugin root>/.agent/skills/task-validation/SKILL.md` "Browser setup" says. Without Playwright CLI,
browser scenarios run one at a time in the browser tool the session has.

- Scenarios the author marked `Parallel: yes` may run together, four testers at most.
- Scenarios sharing a `Group: env-<name>` go to **one** tester, who runs them in
  the order written, in one go, and writes one evidence folder per scenario. Do not
  give them to separate testers: each would set up and tear down the same service. A
  group is never parallel with another scenario that uses that service; it may run
  beside scenarios that do not.
- A browser scenario runs in parallel only when its tester has a browser of its own
  (its own browser process or automation session, such as a named Playwright CLI
  session `-s=<scenario-id>`, not tabs of a shared browser tool)
  and a copy of the app with its own data. The `Verification environment` says how to
  start such a copy. Start one copy per parallel tester before the run and stop them
  after. Without both, browser scenarios run one at a time: testers that share a
  browser or the same app data produce results that look exactly like real bugs.
- Start the slow scenarios (browser ones, env groups) first and fill the free slots
  with quick api and cli ones, so the run ends when the longest one does. Start every
  parallel scenario at once up to the cap; do not wait for a batch to drain.
- A tester that returns `blocked` is not retried with a different approach. The author
  decides what it means.

## 4. Judge

Send the same author every tester's report and evidence folder path, with the task
"judge". If that agent is gone, start a new one with `author.md`, `Scenarios.md` and
the same task.

The author may ask for scenarios to be run again, alone, each by a new tester: it must
do so before any failure counts, and asks for all of them in one batch. Run that batch
together (the same parallel rules apply), then hand back the results. A second batch
only when a re-run showed something new. It writes
`Validation.md` with `status: pass` or `status: fail`.

## 5. Report

Show the user: the status, counts per verdict against the budget, each failure with expected, observed and
its evidence path, the inconclusive scenarios, the coverage gaps, and the criteria that
still need a human. This command fixes nothing and reopens no task. Fixing is the
user's call, or `/to-feature`'s when it runs this as its validation phase.

Re-running the command on a feature that has a `Validation.md` starts a new round: the
author keeps the scenarios, adds what a revised PRD needs, and only scenarios that
failed, were inconclusive, are new, or were corrected run again.
