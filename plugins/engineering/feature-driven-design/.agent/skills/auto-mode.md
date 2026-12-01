# auto-mode

`<plugin root>` is the fddd plugin's folder; this file is `<plugin root>/.agent/skills/auto-mode.md`.

The user picks this at `/to-feature`, `to-engineering` or `continue_task`, or sets `mode: auto`
in `.agent/config.yml`, and it is stored
as `mode: auto` in `Engineering.md`. The agent builds the whole feature without asking,
then proves it works, and records every decision so the user can judge them afterwards.

An approved `PRD.md` and `Design.md` stay fixed. Started at `to-engineering` or
`continue_task`, auto mode decides how, never what. Started at `/to-feature`, it first
writes and approves the PRD and the Design from the user's idea, as `## Product and
design` below says; from then on they are fixed the same way.

The saved `.agent/config.yml` is re-read at the start of every phase and task
(`<plugin root>/.agent/skills/config.md`): a change the user saves mid-run applies from the next one.

## Who decides

Every decision is made by Opus at high effort.

- **Running as Opus at high effort or above:** decide yourself.
- **Any other model, or effort unknown:** spawn a subagent with model Opus and effort high,
  once per decision. Give it the question, the options, and the PRD, Engineering and task
  context it needs. It returns the choice, the rejected options and the reason. Do not
  decide yourself, and do not fall back to a cheaper model.
- **Neither is possible:** set the task to `review`, write the reason in `why_stuck`, and
  carry on with other tasks.

In a `/to-feature` run each phase has its own agent, and that agent is the decider for
its phase: Opus at high effort for product and engineering, Opus at medium effort for
design. Tasks are built by Sonnet at medium effort, which never decides: it returns the
question, and Opus at high effort decides it.

A decision is anywhere manual mode would ask the user, or where reasonable options differ
in behaviour, contracts, data shape, scope, dependencies or how something is tested. That
includes choices written into `Engineering.md`. Mechanical work is not a decision.

Whoever decides first checks the facts the choice rests on, as `<plugin root>/.agent/skills/research.md`
says, and lists what it read on the entry's `Sources:` line. A subagent decider gets that
path in its brief.

## Product and design

Only in a run started by `/to-feature`. Create `Decisions.md` before the first question,
so a run that dies can be resumed in the same mode.

**Product.** Follow the `/to-product-enforcement` contract, with these changes:

- Do the reconnaissance. Do not send the interview or wait for answers.
- Every question it would have asked is a decision. Take the recommended answer; where
  it gives none, the decider chooses. Log each one under `## Product`.
- A question only the user can answer, such as evidence or intent, is recorded as "none
  given". Never invent a fact, a number or a quote to fill it.
- Every answer the user did not give is `[ASSUMED]` in the PRD.
- An open question that would change scope or a Must story is settled by the decider
  and logged. If the decider cannot settle it, stop: this is a hard blocker.
- The checker must pass with no errors. Then the decider judges the PRD against the
  contract's "ready to draft" list, sets `status: approved` and `approved_at`, and logs
  the approval.

**Design.** When the PRD says `design: required`, follow the `/to-design` contract, with
these changes:

- Build `Design.md` and the mockups, and open every mockup in a real browser at both
  widths, as the contract says.
- Each choice the contract would show the user is a decision, logged under `## Design`.
- The decider judges the mockups against the PRD's Must stories and the contract's
  accessibility and `ai-tells` checks, has what fails fixed, then sets `status: approved`
  and `approved_at`, and logs the approval.

## The run

1. Decide and log whether `Engineering.md` is good enough, fix it, then set `status:
   approved` and `approved_at`.
2. Run `continue_task` on the lowest-numbered unblocked `todo` task. Repeat, one task at a
   time, until none are left. Do not stop to report between tasks. A problem outside the
   task is parked as `<plugin root>/.agent/skills/park-issue.md` says: it is not a decision and it does
   not stop the run.
3. Tasks with `validation.mode: human`: run every check you can, have the decider judge
   the result, and set `done`. Log it. A `Verified by: human` criterion stays open under
   `## Human checkpoints` and does not hold the task back.
4. After 3 distinct failed approaches, a task goes to `review` with `why_stuck`. Carry on
   with every task it doesn't block.
5. `NN-revalidate-feature` proves the whole feature. A failing check reopens the task that
   owns it, unless that task is stuck, and the run continues from there. It stops when
   every check passes or only stuck tasks remain.
6. In a `/to-feature` run, `/to-validate` comes here: an author who never reads the code
   writes black-box scenarios, testers run them, the author judges. A failed scenario
   reopens the task that owns it, as a failed revalidation check does, tagged
   `validation`. After two fix rounds that still fail, the run stops and reports.
7. `NN-update-root-docs` runs, then `NN-capture-evidence` last when the plan has it.
8. In a `/to-feature` run with `self_review.run` on and a PR open,
   `/to-self-review-merge` comes here: a reviewer that built nothing reviews the PR and
   settles its findings with an architect and a product owner agent. A finding they
   agree on reopens the task that owns it, tagged `review`; `self_review.fix_rounds` rounds at most. A
   script scores the risk. The PR merges only when the verdict is `merge` and
   `self_review.merge` is `auto`; otherwise the user gets what needs their review.
9. Write the `## Outcome` section and show the user: tasks done and stuck, acceptance
   criteria passed and failed, issues parked in `.agent/issues/`, what to check first, and
   the path to `Decisions.md`. In a
   `/to-feature` run, what to check first starts with the product and design decisions.

## What auto mode never does

It widens no permission the user has set. Without the user, it never commits, pushes or
merges (except as the user's `git.commit`, `git.push`, `git.pr` and `self_review.merge`
config keys allow, per `<plugin root>/.agent/skills/config.md`),
changes real data, calls a paid or external API, deletes anything hard to restore, or
touches secrets. It never changes the meaning of an approved PRD or Design. If a task needs one of
these: skip that step, set `review` with `why_stuck`, log it, and carry on. Reading public
documentation to check a fact is not one of these (`<plugin root>/.agent/skills/research.md`).

Acceptance criteria marked `Verified by: human` are never self-certified. Gather the
evidence and list them under `## Human checkpoints`. The feature isn't accepted until the
user approves them.

## The decision log

Write `Decisions.md` in the feature folder from `<plugin root>/.agent/features/templates/DECISIONS.md`:

- `## Product` and `## Design` hold the decisions of a `/to-feature` run, numbered `P1`,
  `P2` and `DS1`, `DS2`. Each ends with the approval of its document. Other runs leave
  them out.
- `## Feature` holds decisions that shape the whole feature. Number them `F1`, `F2`.
- One `## NN-<slug>` section per task, numbered `NN.1`, `NN.2`. A task with none says `No
  decisions.`
- Write each entry when the decision is made, not at the end, so a run that dies leaves
  its log behind.
- `Decided by` names the model and the effort requested. A subagent's own report of its
  effort is not proof of the setting, so quote it rather than rely on it.
- When the PRD says `size: small`, each entry is one line: `- **P3** — <question>: <choice>,
  because <reason>. <model, effort>.` Add `Sources:` only for a fact from outside the repo.
  A decision that changes a Must story's behaviour keeps the full form.
