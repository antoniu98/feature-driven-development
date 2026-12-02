---
name: to-pickup-issue
manual_only: true
disable-model-invocation: true
argument-hint: "[<issue file or words from its title>]"
description: "MANUAL INVOCATION ONLY. Do not load or use this skill unless the user explicitly types the slash command /to-pickup-issue or names this skill by name. Never trigger it automatically from a bug report or a request to fix something. When explicitly invoked in a Feature-Driven-Design repo, it takes one parked issue from .agent/issues/ and carries it from open to closed: claim it, reproduce it at the current commit, confirm the root cause, agree the fix, fix it, prove it, and record the resolution in the issue file. A fix that turns out to be a feature is handed to /to-feature."
---

# `to-pickup-issue`

Takes one parked issue from `open` to closed. Issues are written during other work by
`${CLAUDE_SKILL_DIR}/../../.agent/skills/park-issue.md`, which also defines the file.

One issue per run. The issue file is the record: every step below ends by writing to it,
so anyone can stop here and someone else can continue from the file alone.

Issues live in `.agent/issues/`. Read the saved `.agent/config.yml` fresh before you
start, as `${CLAUDE_SKILL_DIR}/../../.agent/skills/config.md` says.

## 1. Choose

- The user named an issue → take that one.
- Otherwise print the `status: open` issues as a table (title, severity, times seen,
  found, file), highest severity first, then most `## Seen again` lines. Recommend the
  first and ask which one.

Refuse an issue that is not `open`. `in_progress` means someone has it: say who
(`picked_by`) and stop. The one exception is an issue you are asked to continue: go on
from the last section written in its file.

## 2. Claim

Set in the header, before anything else, so nobody takes it twice:

```yaml
status: in_progress
picked: YYYY-MM-DD
picked_by: <branch>
```

## 3. Reproduce at the current commit

The file was written at an older commit by someone who did not investigate. Trust
nothing in it until you have seen the problem yourself.

- Run the steps to reproduce. If they are missing or `not verified`, work them out and
  write the ones that work into the file.
- **It reproduces** → go on.
- **It does not** → find out why with `git log <commit>..HEAD -- <the files in where>`.
  Close it (step 8) with `closed_because: already fixed in <sha>` or
  `closed_because: cannot reproduce`, and stop. Do not go looking for a bug to fix.

## 4. Confirm the root cause

The `## Possible causes` are guesses. Pick the most likely, find the evidence that
proves or kills it, and repeat until one is proven. Then write:

```markdown
## Root cause
<What is wrong and where (file:line), and the evidence that proves it.>
```

If the cause is somewhere other than the issue said, correct `where` and `title`. The
file name stays: other files may point to it.

## 5. Agree the fix

Before changing code, write the plan in the file and show it to the user:

```markdown
## Fix plan
<The change, at the root cause. Everything else it reaches: callers, tests and docs
that depend on the wrong behaviour today. How it will be proven.>
```

Then decide the size:

- **Small** (the change and what depends on it, no decision about how the product
  should behave) → wait for the user's go-ahead, unless they already said to fix
  without asking or `mode` is `auto`.
- **Big** (a design decision, a change in behaviour users rely on, or work across many
  areas) → this is a feature, not a fix. Close the issue (step 8) with
  `closed_because: promoted to /to-feature`, give the user the root cause and plan
  as the idea to start `/to-feature` with, and stop.

## 6. Fix

- Where the repo has tests: first a test that fails because of the problem, then the fix.
  A test that already fails because of it is that test.
- Fix the root cause, once. No workaround beside it.
- Change what depended on the wrong behaviour (a test passing the wrong value, a doc
  describing it) in the same change.
- Nothing else. Another problem you meet is parked, as `${CLAUDE_SKILL_DIR}/../../.agent/skills/park-issue.md` says.

## 7. Prove it

- The steps from step 3 now give the right result. Copy the output. Real runtime
  behaviour, as `${CLAUDE_SKILL_DIR}/../../.agent/skills/task-validation/SKILL.md` says: grep is never proof.
- The tests for what the change reaches pass. A test that fails for another reason is
  not yours: leave it, and park it if it has no issue file yet.
- Anything you could not check, say so in the resolution.

If the fix does not work, do not stack a second fix on top: undo it and return to
step 4. After three approaches that failed, set `status: open`, remove `picked` and
`picked_by`, and write what was tried under `## Attempts` (tried, failed because,
lesson) so the next person does not repeat it. Tell the user.

## 8. Close

```yaml
status: fixed            # or closed, with closed_because and no fix_commit
closed: YYYY-MM-DD
fix_commit: <sha, or "uncommitted on <branch>">
```

Keep `picked` and `picked_by`: they say who did it.

```markdown
## Resolution
<Root cause in one line. What changed, file by file. How it was proven, with the output.
What was not checked.>
```

For `closed`, the resolution is the reason and the evidence for it (the output showing
it no longer reproduces, the commit that fixed it, or where it was promoted to).

Never delete the file. Commit only when the user says so or `git.commit` in the config
is not `never`; the fix and the issue file go in one commit, alone:
`fix(<area>): <issue title>`.

Finish with one line: `Fixed: <title> → <path>`, or `Closed: <title> (<reason>)`.
