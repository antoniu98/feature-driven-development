# park-issue

Stay on the task you were given. A problem you find along the way that the task can be
delivered without is written to a file in `.agent/issues/` and left alone: not fixed,
not investigated. Every phase uses it, and most of all the build.

A fix nobody asked for lands in a diff somebody has to review, and the investigation
behind it uses up the context the task needs. A problem only mentioned in the chat is
lost when the session ends. The file keeps the problem; your context goes back to the
task.

## 1. Is it part of the task?

Ask: **can the task be delivered and validated without touching this?**

- **No** → it is part of the task. Make the smallest fix that unblocks you and say so
  in your summary. Do not park it.
- **Yes** → park it. A one-line fix is still parked.
- **Cannot tell** → run at most one command to find out. Still unsure → park it with
  `blocks_task: unknown` and tell the user.

Applies to: a bug, a failing or flaky test that is not yours, a wrong doc, a security
smell, tech debt. It does not apply to a new decision, term or pattern: those go to
`self-improve`.

## 2. Where

`.agent/issues/YYYY-MM-DD-<short-slug>.md`, one file per issue. The folder is created
the first time it is needed. Issue files are committed, so they reach the main branch
with the feature that found them.

## 3. Check it is not already parked

Search `.agent/issues/` for the file name, symbol or error text. If an open issue
describes the same problem, do not write a second file, and do not skip it either: add
one line under its `## Seen again` heading (date, the task you were on, any new fact).
How often a problem is hit is what decides when it gets fixed.

## 4. Write only what you already know

Do not investigate. Everything in the file comes from what is already in your context:
the output you saw, the code you read. The only commands you run for it are
`git rev-parse --short HEAD` and `git branch --show-current`, for the header. Mark
anything you did not run or confirm as `not verified`. A guess labelled as a guess is
useful; a guess written as a fact sends the next person the wrong way.

```markdown
---
title: <one line: what is wrong, not what to do>
status: open            # open | in_progress | fixed | closed
severity: medium        # high: data loss, security, wrong results for users | medium: wrong behaviour with a workaround | low: cosmetic, docs, debt
blocks_task: no         # no | unknown
found: YYYY-MM-DD
found_during: <feature folder and task id, e.g. 0004-payments/03; and the branch>
commit: <short sha of HEAD>
where: <file:line, one per place>
---

## What happened
<What you saw, and what should have happened instead.>

## Evidence
<The exact output, error or code excerpt, copied, not paraphrased.>

## Steps to reproduce
<Numbered commands from a clean checkout. Write "not verified" if you did not run them.>

## Possible causes
<Most likely first, each with why you think so and a confidence: high / medium / low.>

## Possible solutions
<One line each, with the tradeoff. Do not implement any.>

## Seen again
<Empty at first.>
```

## 5. Go back to the task

- Tell the user in one line, at that moment: `Parked: <title> → <path>`.
- List every issue parked in the run in your final summary.
- A problem you name in your summary has a file. Mentioned only in chat, it is lost
  when the session ends, however small it is.
- Leave no trace of it in the code: no fix, no `TODO` comment, no skipped or deleted
  test, no changed assertion. A failing test that is not yours stays failing; report it as
  parked instead of claiming the suite is green.

## Listing and picking up

When the user asks what is parked: print the open issues as a table (title, severity,
times seen, found, file). `/to-pickup-issue` takes one from `open` to closed and owns
every status after `open`. Never delete an issue file.
