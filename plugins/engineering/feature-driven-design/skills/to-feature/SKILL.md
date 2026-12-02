---
name: to-feature
manual_only: true
disable-model-invocation: true
argument-hint: "[<rough feature idea> | <0NNN-slug>] [--auto | --manual] [--small | --standard]"
allowed-tools: Bash(python3 ${CLAUDE_SKILL_DIR}/../to-product-enforcement/scripts/check_prd.py *), Bash(python3 ${CLAUDE_SKILL_DIR}/../to-engineering/scripts/pr_evidence.py *)
description: "MANUAL INVOCATION ONLY. Do not load or use this skill unless the user explicitly types the slash command /to-feature or names this skill by name. Never trigger it automatically from a feature request or a request to build something. When explicitly invoked, it runs the whole Feature-Driven-Design flow on a rough idea, in order: product (PRD), design and mockups when UI changes, engineering and tasks, the build, black-box validation, and when the config asks for it a review of the pull request with a risk score that decides between merging and a human review. In manual mode it stops at each approval gate; in auto mode it decides everything itself, logs every decision, and stops only on a hard blocker or when the feature is complete."
---

# `to-feature`

One command for the whole feature flow: product → design → engineering → build →
validate → review and merge. It adds
no method of its own. Each phase is run by that phase's contract; this skill only orders
them, carries the mode, and decides when to stop.

**Invocation:** on demand only, via `/to-feature`. If you are reading this without the
user having explicitly asked for it, stop and handle their request normally.

User arguments (may be empty): $ARGUMENTS

## The phases

Plugin root is `${CLAUDE_SKILL_DIR}/../..`. Every other path is in the target repo, the
current working directory.

| # | Phase | Contract to read in full and follow | Done when |
|---|---|---|---|
| 1 | Product | `${CLAUDE_SKILL_DIR}/../to-product-enforcement/SKILL.md` | `PRD.md` has `status: approved` |
| 2 | Design (run by the product agent when the PRD says `size: small`) | `${CLAUDE_SKILL_DIR}/../to-design/SKILL.md` | `Design.md` has `status: approved`, or the PRD says `design: none` |
| 3 | Engineering | `<plugin root>/.agent/commands/to-engineering.md` | `Engineering.md` has `status: approved` and tasks exist |
| 4 | Build | `<plugin root>/.agent/commands/continue_task.md`, repeated | every task but `NN-update-root-docs` and `NN-capture-evidence` is `done`, or stuck in `review` |
| 5 | Validate (skipped when `validation.run` is `never`; asked when `ask`) | `${CLAUDE_SKILL_DIR}/../to-validate/SKILL.md` | `Validation.md` has `status: pass` |
| 6 | Close | `continue_task` on `NN-update-root-docs`, then on `NN-capture-evidence` when the plan has it | those tasks are `done` |
| 7 | Review and merge (runs by default whenever a PR was opened; skipped when `self_review.run` is `never` or there is no PR; asked when `ask`) | `${CLAUDE_SKILL_DIR}/../to-self-review-merge/SKILL.md` | `Review.md` has `status: merge` or `human_review` (`changes_requested` means a fix round; see below) |

Read a contract with the Read tool when its phase starts, not before. Do not call the
Skill tool for a phase: these contracts are followed here, as part of this run. Inside
the product and design contracts, `${CLAUDE_SKILL_DIR}` means that contract's own folder; run its
checker as `python3 ${CLAUDE_SKILL_DIR}/../to-product-enforcement/scripts/check_prd.py <prd>`.

**Config first.** Before step 1, read the saved `.agent/config.yml` fresh, as
`<plugin root>/.agent/skills/config.md` says (the plugin root is `${CLAUDE_SKILL_DIR}/../..`), and obey it. Read it again at the start of every phase and task of a run. Never read the
`.agent/config.draft.yml` draft.

## 1. Start

1. **Check the repo.** `.agent/features/` must exist. If not, stop and name
   `/onboard_repo`.
2. **Find the starting point.**
   - The argument is an existing `0NNN-slug`: resume. Start at the first phase in the
     table that is not done. A `Decisions.md` without `finished_at` means the run was
     auto; keep that mode unless a flag says otherwise.
   - Otherwise the argument is the idea, and the run starts at phase 1. With no idea and
     nothing in the conversation, ask for it in one line and stop.
3. **Read the config** (`<plugin root>/.agent/skills/config.md`). Apply `git.worktree`
   now, so every phase runs in the worktree.
4. **Ask the mode**, unless a flag, the `mode` config key or a resumed run gave it, and
   wait for the answer:
   - **Manual:** you answer the product questions and approve the PRD, the design and
     the engineering doc. The run pauses at each of those and continues when you approve.
   - **Auto:** the agent answers its own questions, approves its own documents, builds
     and validates the feature, and logs every decision. It stops only on a hard blocker
     or when the feature is complete.
5. **Size.** `--small` or `--standard` sets the PRD's `size` and the product agent keeps
   it. Without a flag, the product agent sets it by the PRD template's rules. A `small`
   feature runs lighter (product and design in one agent, at most 3 build tasks, a
   one-line decision log), as the phase contracts say; validation and review do not change.

## 2. Run the phases in order

Pass the mode into phases 3 to 6 as `--auto` or `--manual`, so they do not ask again.

**Manual.** Follow each contract as written. When a contract hands over for approval,
stop there. When the user approves, set nothing yourself: check the document says
`status: approved`, then start the next phase without being asked.

**Auto.** Follow `<plugin root>/.agent/skills/auto-mode.md` from the first phase to the
last; it wins over an older copy in the target repo. It says who decides, how the product questions are answered without the user, how
each gate is approved, and what to log. Do not report or pause between phases or tasks.

**When validation fails.** `/to-validate` only reports. Here the failures get fixed:

- Manual: show the report and ask the user which failures to fix.
- Auto: reopen the task whose checks carry the failed criterion's id. For a regression
  with no criterion, reopen the task that changed that area, or add a fix task before
  the closing tasks. Reopen as `to-engineering` describes for revalidation, with the
  `failed_attempts` entry tagged `validation`.
- Give the build agent the failure's Expected, Observed and evidence path only. It never
  sees `Scenarios.md`: a builder who knows the test builds to the test.
- When the fixes are done and `NN-revalidate-feature` passes again, run phase 5 again. It
  re-runs only what failed. Two fix rounds at most.

**When the review asks for changes.** `/to-self-review-merge` only reports. Here the
findings get fixed, as its "When `/to-feature` runs this" section says: the owning task
is reopened tagged `review`, the build agent gets the finding and nothing else, and
after `NN-revalidate-feature` passes (and `NN-capture-evidence` again when the fix
changed UI) the fix is committed, pushed and reviewed again.
`self_review.fix_rounds` fix rounds at most (2 by default); then the review is scored with `--final`. A `human_review`
verdict is not a failure and not a blocker: the run ends there, with the PR open.

## 3. Agents

Each phase is done by a subagent. These are the defaults; `agents.*` in the config and then
the user's words in the invocation override them.

| Phase | Model | Effort |
|---|---|---|
| Product | opus | high |
| Design | opus | medium |
| Engineering | opus | high |
| Build, one agent per task | sonnet | medium |
| Validate | opus high writes and judges the scenarios, sonnet medium runs each one | |
| Review and merge | a new opus high agent reviews; the engineering and product agents' settings answer its findings | |

This session only orchestrates: it spawns the agent, checks the result, and moves on.

- **Brief.** Give each agent the contract path, the feature folder, the mode, and in auto
  mode the `auto-mode.md` path. Nothing else: it reads the documents itself. It writes
  into the feature folder and returns a short report.
- **Decisions in auto mode.** The product, design and engineering agents decide for their
  own phase and log it. A build agent never decides: it stops and returns the question.
  Get it decided as `auto-mode.md` says, log it, and send the answer back to the same
  agent.
- **Manual mode.** The product interview, the design iteration and every approval are
  conversations with the user, so they stay in this session. Use the phase's agent for
  the work around them: reconnaissance, building mockups, writing `Engineering.md` and
  tasks, building a task.
- **Check before moving on.** Read what the agent left, not only its report: the
  document and its `status`, the checker's output, the task JSON and the evidence its
  checks recorded. Send inadequate work back with the specific fault.
- **Small features.** When the approved PRD says `size: small` and `design: required`,
  send the design contract to the product agent that wrote the PRD instead of spawning a
  design agent: it already holds the research. Check the PRD before you send it.
- **One writer.** Tasks run one at a time, in order. Two agents never change code at once.
- If the harness cannot set a model or effort, run the phase in this session and name the
  real model wherever a decision is logged.

## 4. Hard blockers

Auto mode stops, and says exactly what is needed, only for these:

- no idea was given, or the idea is too thin to name a problem and who has it
- the repo is not onboarded
- no Opus decider is available, as `auto-mode.md` defines it
- an open question the decider cannot settle would change scope or a Must story
- every remaining task is stuck in `review`
- the PRD names no local or test environment to validate against
- validation still fails after two fix rounds

Anything else is not a blocker. A step auto mode may never take (commit, push, real
data, a paid or external API, secrets, a hard-to-restore delete) is skipped and logged,
and the run goes on. Reading public documentation to check a fact is not one of these
(`<plugin root>/.agent/skills/research.md`). A failing task goes to `review` after 3 distinct approaches and the
run goes on with every task it does not block.

## 5. Finish

The feature is complete when `NN-revalidate-feature` passes, `Validation.md` says
`status: pass`, and `NN-update-root-docs` and `NN-capture-evidence` (when the plan has it) have run. Then commit, push and open the PR as
the config says (below), and run phase 7 when it applies. Show the user what `auto-mode.md` asks for in `## Outcome`, and lead with:

1. the product and design decisions most worth a second look, with their ids
2. the validation result: scenarios failed, inconclusive, and the coverage gaps
3. the `## Human checkpoints` still waiting for them
4. tasks done and stuck, and the paths to `Decisions.md` and `Validation.md`
5. when phase 7 ran: its verdict and score, whether the PR was merged, and when a person
   must review, the `What needs your review` list from `Review.md`, first of all

Commit, push and PR, as `<plugin root>/.agent/skills/config.md` says: commit when `git.commit` is
`on_complete` (`per_task` commits happened during the build), push when `git.push` is
`on_complete`, and open the PR when `git.pr` asks for it, giving the user the PR link.
With a key at `never`, that step is skipped. In manual mode, end with the same summary without the decision ids.
