# Task <NN> — <task-slug> — Report

**Status:** <done | review | abandoned>
**Date:** <ISO date>

<!--
  Per-task write-up at reports/NN-<slug>.md. Hand-authored by continue_task. Not a
  projection. Optional — write one when the work had a story the task JSON shouldn't
  carry. The task JSON stays a precise spec; this file carries the narrative.
-->

## What changed

- `<path/to/file>`
  - <the change, in terms of behavior, not diff noise>
- `<path/to/other>`
  - <…>

## Validation evidence

<!-- Actual output. "Ran the checks, all pass ✓" is not evidence. -->

### <check 1 — what it proves>

```
<command>
```

```
<raw output>
```

### <check 2 — error path / edge case>

```
<command + output>
```

Replayable scripts for these checks: `../scripts/<NN>-<task-slug>/`.

## Deviations from the task spec

- <anything implemented differently from `description`/`deliverable`, and why. If the
  spec fields were updated instead, say so and point at the change.>

## Gotchas / tooling drift

- <anything that cost time and would cost the next agent the same time: version skew,
  a generator that needed a manual patch, a flag that isn't documented upstream.
  Consider also proposing it via self-improve so it reaches docs/architecture.md or
  docs/glossary.md.>

## Follow-ups

- <work deliberately left out of this task, and where it landed (new task id, or
  nowhere yet)>
