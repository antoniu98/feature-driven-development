---
name: to-simple-thing
manual_only: true
disable-model-invocation: true
argument-hint: "[<the fix or small feature> | <0NNN-slug>] [--manual]"
allowed-tools: Bash(python3 ${CLAUDE_SKILL_DIR}/../to-engineering/scripts/pr_evidence.py *)
description: "MANUAL INVOCATION ONLY. Do not load or use this skill unless the user explicitly types the slash command /to-simple-thing or names this skill by name. Never trigger it automatically from a request to fix or build something. When explicitly invoked in a Feature-Driven-Design repo, it runs a mini feature for a fix or a small change that needs no PRD: one agent plans it (with a short design note when the UI changes), builds it, checks it at runtime, writes Simple.md, commits, pushes, opens a pull request with a full description, has one fresh agent review it, and merges it when the review leaves nothing open and CI is green. Auto by default; --manual pauses at the plan and before the merge. Work too big or too risky for this is sent to /to-feature."
---

# `to-simple-thing`

A mini feature: for a fix or a small change that does not deserve a PRD. The full flow's
phases collapse into one agent, which is architect and builder at once, and the checks
are lighter. What stays: a record in the feature folder, proof from real runtime
behaviour, a pull request a person can read, and a review by an agent that did not build it.

**Invocation:** on demand only, via `/to-simple-thing`. If you are reading this without
the user having explicitly asked for it, stop and handle their request normally.

User arguments (may be empty): $ARGUMENTS

Plugin root is `${CLAUDE_SKILL_DIR}/../..`. Every other path is in the target repo, the
current working directory. `F` is the feature folder, `.agent/features/0NNN-<slug>`.

**Config first.** Read the saved `.agent/config.yml` fresh, as
`<plugin root>/.agent/skills/config.md` says, and obey it (the version check included).
Read it again before steps 6 and 8. Never read `.agent/config.draft.yml`.

**Mode.** Auto unless `--manual` is given. The `mode` config key does not apply here:
choosing this command is choosing auto. In auto mode you decide everything yourself and
log it; you stop only on a step below that says stop.

## 1. Start

1. `.agent/features/` must exist. If not, stop and name `/onboard_repo`.
2. An existing `0NNN-slug` with a `Simple.md` resumes it: carry on from the first step
   below whose output is missing. Otherwise the argument is the ask. With no ask and
   nothing in the conversation, ask for it in one line and stop.
3. Apply `git.worktree` as `config.md` says, and do every step there.

## 2. Is it simple?

Read what the ask touches (the code, `docs/business.md`, `docs/architecture.md` when it
crosses capabilities) before judging. It is **not** simple, and goes to `/to-feature`,
when any of these hold:

- it needs a product decision: who it is for, what it should do, or what is out of scope
  is not clear from the ask and the code
- it changes a database schema or migrates data, or changes infrastructure, CI, an
  environment variable or a secret
- it touches login, permissions, payments or money
- it changes a published contract (an API other code or other teams call)
- it needs more than about three areas of the code, or new screens rather than a change
  to an existing one

Not simple: stop, say which rule it hit, and give the ask as the idea to start
`/to-feature --small` with. Create nothing. A wrong "simple" costs more than a lighter
flow saves.

## 3. Plan

Take the next free number in `.agent/features/` (the highest `0NNN` plus one) and a short
kebab-case slug. Write `F/Simple.md`:

```markdown
---
title: <one line, as the PR title>
kind: fix | change
status: planned        # planned → built → checked → pr_open; human_review when it stops for a person
mode: auto | manual
created: YYYY-MM-DD
branch: <branch>
pr: null
---

# <title>

## Ask
<The user's words, then the problem in one or two lines: what is wrong or missing, for whom.>

## Plan
<What changes, file by file, at the root cause for a fix. What else it reaches: callers,
tests, docs. How it will be checked at runtime.>

## Design
<Only when the UI changes. Which existing screen, component and pattern it follows, and
the states it must handle (empty, loading, error). No mockups. Otherwise: "No UI change.">

## Decisions
- **D1** — <question>: <choice>, because <reason>. <model, effort>

## Checks
## Outcome
```

- Check facts from outside the repo first, as `<plugin root>/.agent/skills/research.md`
  says, when a choice rests on one (a dependency's API at the pinned version, a standard).
- When the UI changes, follow the existing design: read the screen and the components it
  uses, and the repo's `docs/design-rules.md` when there is one. A change that needs a new
  visual pattern is not simple (step 2).
- **Decisions.** Anywhere reasonable options differ in behaviour, data shape or how
  something is tested. One line each. Run as Opus at high effort or above to decide
  yourself; on any other model, have an Opus high subagent decide each one, as
  `<plugin root>/.agent/skills/auto-mode.md` says under "Who decides".
- **Manual mode:** show the plan and the design note, and wait for the user's go-ahead.

## 4. Build

- Where the repo has tests: first a test that fails because of the problem or the missing
  behaviour, then the code that makes it pass.
- A fix fixes the root cause, once. Change what depended on the wrong behaviour in the
  same change.
- Nothing outside the plan. A problem you meet that the change can be delivered without is
  parked, as `<plugin root>/.agent/skills/park-issue.md` says, and you go back to the change.
- The plan turns out wrong or bigger: update `## Plan` and log a decision. If it now hits
  a rule in step 2, stop as step 2 says, and keep what is built uncommitted on the branch.
- After three distinct approaches that failed, stop: set `status: human_review`, write
  what was tried under `## Outcome`, and tell the user.

Set `status: built`.

## 5. Check

Lighter than the full flow: no black-box scenarios, no tester agents. Still never grep.

1. Run the repo's own tests, lint, type check and build (whatever it has). All must pass.
   A failure that is not caused by this change is parked, not fixed, and said in the PR.
2. Exercise the change itself, at runtime, as
   `<plugin root>/.agent/skills/task-validation/SKILL.md` says: the request, the command,
   or the screen, with the real output. For a fix, the steps that showed the problem now
   show the right result.
3. **UI changed:** capture the screen before and after at desktop and mobile width, and
   one short recording of the change in use, into `F/evidence/`, with
   `F/evidence/evidence.md` in the shape `to-engineering.md` gives `NN-capture-evidence`
   (`# Evidence, <slug>`, a provenance line, `Walk order:` with one numbered line per file
   quoting what is visible, `Not shown:`). Use the browser that `task-validation` names.
4. Write each check under `## Checks`: the command or steps, the result, the output (cut
   to what proves it). Then a `Not checked:` line, even when it is "nothing".

Any check fails: back to step 4. Set `status: checked`.

## 6. Commit, push, open the PR

Re-read the config. Each step obeys its key as `config.md` says (commit, push and PR
default to `on_complete`). With a key at `never`, stop there and say what was skipped.

1. **Commit** what the change touched and `F/`, nothing else:
   `fix(<area>): <title>` or `feat(<area>): <title>`. `git.commit: per_task` means one
   commit here.
2. **Push** the branch. Never to the default branch, never `--force`.
3. **Visual proof.** Run
   `python3 ${CLAUDE_SKILL_DIR}/../to-engineering/scripts/pr_evidence.py --feature F --base <default branch>`.
   Exit 1: capture what it lists (step 5.3), commit, push, run it again. Never edit the
   evidence to pass it.
4. **Write the body** to `F/review/pr.md` (local, like the rest of `review/`), then
   `gh pr create --title "<title>" --body-file F/review/pr.md` (add `--draft` when
   `git.pr_draft`). Set `pr:` in `Simple.md` and `status: pr_open`; commit and push that.

The body is for a person who has not seen this conversation. Every line is a fact from
`Simple.md`, the diff or a check's output; nothing invented, no praise:

```markdown
## Why
<The problem in two or three lines: what was wrong or missing, who it hit, how it showed.>

## What changes
- <Each behaviour change, then the files that carry it. For a fix: the root cause,
  file:line, and why the change fixes it there.>

## Decisions
- <Each D-entry in one line, with the rejected option when it was close. "None" when none.>

## Validation
- <Each check from ## Checks: what ran and its result.>
- Not checked: <from Simple.md>.

## Screenshots
<The `## Visual proof` block pr_evidence.py printed, as printed: what was tested as a
short numbered list, the screenshots below it. With no UI change: "None: no UI change.">

## Risk
<What could break and where to look first, in one to three lines. Issues parked in
.agent/issues/ while doing this, by file.>

Record: `.agent/features/0NNN-<slug>/Simple.md` · made with `/to-simple-thing`
```

End it with the attribution lines the session's instructions give for PR descriptions,
if any.

## 7. Review

One reviewer, no score.

1. Spawn a **new** agent (Opus, high effort; `agents.review` in the config overrides it)
   that did not build the change. Brief it with: the repo, `F/Simple.md`, the PR number,
   the base branch and the head commit. Its task:

   > Review this pull request against `Simple.md`. Read the diff and the code it
   > connects to, not only the diff. Report findings as `severity` (high | medium | low),
   > `where` (file:line), `problem`, `expected`. High: wrong behaviour, data loss, a
   > security hole, or a change a `git revert` would not undo. Medium: a real bug in an
   > edge case, a missing check the plan promised. Also say `gate: true` when the change
   > hits a rule of "Is it simple?" (copied into the brief). Do not fix anything. Write
   > the findings to `F/review/findings.md` and return them.

2. High or medium findings: fix them (step 4, then step 5), commit, push, and send the
   same reviewer, or a new one with the old findings, the task "check the fixes". **One
   fix round.** Low findings are listed in the PR comment and left.
3. Post the reviewer's findings, and what was fixed, as one PR comment:
   `gh pr comment <n> --body-file F/review/comment.md`.
4. Write `## Outcome` in `Simple.md`: the PR link, findings fixed and left, issues
   parked, and what a person should check first. Commit and push it, so the record lands
   with the merge. The merge in step 8 checks CI on this commit.

## 8. Merge

Re-read the config. Merge only when all of these hold; otherwise do not merge, set
`status: human_review`, and say which one failed:

- `self_review.merge` is `auto` (the default) and the user did not say otherwise
- no high or medium finding is open after the fix round, and no `gate: true`
- the PR changes nothing under `.agent/config.yml`, `.agent/fddd.yml`, `.claude/`, a
  `SKILL.md`, a plugin manifest or `CODEOWNERS`: a change to the rules is never merged by
  the rules
- CI is green: `gh pr checks <n> --watch`, 20 minutes at most. A PR with no checks at all
  goes to a person
- `gh pr view <n> --json mergeable,reviewDecision,headRefOid` says `MERGEABLE`, no person
  requested changes, and `headRefOid` is your local `HEAD`

Then `gh pr ready <n>` if it is a draft, and
`gh pr merge <n> --<self_review.merge_method> --match-head-commit <head>`. Never
`--admin`, never `--auto`, never around branch protection. GitHub refuses: report its
message and stop. Do not delete the branch or the worktree; say they are left over.
The merge itself is recorded on GitHub, not in `Simple.md`.

**Manual mode:** ask before the merge, after showing the findings and CI.

## 9. Finish

When the run stopped for a person, add the reason to `## Outcome` and set
`status: human_review`; commit and push it, as the git keys allow, while the PR is open.

Show the user, in a few lines: the PR link, merged or the reason it was not, the decisions
most worth a second look (with their ids), what was not checked, and issues parked.
