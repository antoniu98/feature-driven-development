# research

When to check a source before you decide, where to look, and how to record what you
found. Every phase uses it: product, design, engineering, the build, and the decider in
auto mode.

Your knowledge stops at your training date, and memory alone cannot tell you whether a
library, a standard or a policy has changed since. A decision built on a stale fact reads
as confidently as a correct one, and it ends up in the code. A lookup costs a minute; a
removed API or a wrong version costs a task.

## When to check

Check before deciding when the decision rests on a fact that can change over time:

- how a library, framework, SDK or external API behaves at the version this repo pins:
  its API, defaults, deprecations, breaking changes
- a dependency you are about to add: its current version, whether it is maintained, open
  security advisories
- limits, quotas, pricing or terms of a service the feature relies on
- platform rules: app-store policies, browser support, OS requirements
- the current version of a standard or guideline (WCAG, OAuth, an RFC, Material, HIG)
- laws and regulations: privacy, accessibility, payments
- what comparable products do, when a document will cite it
- anything released or changed after your training data, or a version newer than any you
  know
- an error or tool behaviour you do not recognise, before your second attempt at it
- a fact a document will state as true: `[CONFIRMED]` needs a source

## When not to

- The repo answers it: the lockfile, installed package source and types, vendored docs,
  `--help`, the project's own docs. Look there first; it is the version that runs.
- Stable fundamentals: language semantics, algorithms, protocols that have not moved in
  years.
- The user decided it. Their decision stands; a risk you found is raised once, as the
  phase says.
- The choice is cheap to undo and the task's checks would catch a wrong guess.

## Where to look

In this order, stopping when one answers:

1. the repo, as above
2. official documentation for the exact version in use, through a docs tool when the
   session has one, otherwise the web
3. the official changelog, release notes or migration guide
4. the standard's or regulator's own text
5. anything else (issues, forums, articles) only when the official sources are silent,
   and labelled as such where you use it

When sources disagree, the official one for the version in use wins; say so where it
matters. Keep it proportionate: a few lookups per decision. Research serves the decision,
it is not a report.

## What a query may contain

Queries leave the machine. Name only public things: the library, the version, the
standard, an error message with paths, hostnames, ids and secrets removed. Never the
project's name, internal URLs, user data or code. Use the session's own web and docs
tools, never an API key from the environment or a config file.

Reading public pages is not the "paid or external API" that `auto-mode.md` rules out.
Signing up, posting, sending data or paying is.

## Recording it

- Where the fact is used (PRD, `Design.md`, `Engineering.md`, a task's description, a
  report), add the link, the version it applies to and the date you checked.
- In auto mode, a decision that rested on a source lists it on the entry's `Sources:` line
  in `Decisions.md`.
- No tool available, a permission refused, or sources silent or contradicting: say so.
  Mark the fact `[ASSUMED]` in a PRD, or list it under risks in `Engineering.md`; take the
  option that is easier to reverse; name it in the hand-over. Never present an unchecked
  fact as checked.
