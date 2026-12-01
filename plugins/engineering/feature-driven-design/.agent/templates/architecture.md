# Architecture

<!--
  Engineering POV of this repository. Cross-cutting engineering concerns and
  architectural decisions. Capability-specific deep-dives go to `capabilities/<name>.md`,
  not here.

  Updated via: a feature's NN-update-root-docs task, self-improve proposals,
  or manual edits by an architect. Describe what the system IS NOW — not history.
-->

## System summary

> _(REPLACE: one or two paragraphs on the overall architecture — language, runtime,
>  major components, how they fit together. Empty until the codebase takes shape.)_

## Cross-cutting concerns

The home for engineering concerns that touch more than one capability — authentication
strategy, error-handling conventions, logging, observability, data-flow rules, naming
conventions. Capability-specific deep-dives live in `capabilities/<name>.md`, not here.

> _(Empty until the repo has concrete code.)_

## Testing

> _(REPLACE: one row per test tier, so agents can plan checks by their cost. Empty until
>  the repo has tests.)_
>
> | Tier | Command (and how to select one test) | Usual run time | Parallel flag, and is it safe | Shared resources |
> |---|---|---|---|---|
> | _e.g. unit_ | _`<cmd> ./pkg/...` (`-run <Name>`)_ | _under 10 s_ | _built in; safe_ | _none_ |
> | _e.g. browser e2e_ | _`<cmd> -tags=@<tag>`_ | _~9 min for `@<tag>`_ | _`-concurrency`; unverified_ | _one local stack, one DB_ |
>
> _Run times are measured, with the date measured. Cost classes used in task checks:
>  fast under 30 s, slow 30 s to 2 min, expensive over 2 min._

## Architectural decisions (ADR-style summary)

> _(Lightweight log of why-we-did-it-this-way. Each entry: decision, alternatives,
>  rationale, date. Promoted from `proposed-changes.md` via the self-improve loop.)_

- _none yet_

