# Risk model

How `/to-self-review-merge` decides between merging a pull request and handing it to a
person. `scripts/risk_score.py` implements this file: change both together.

## The idea

A PR may merge without a person only when being wrong is cheap. That takes two things:

1. **A revert undoes it.** If the change is wrong, `git revert` puts everything back.
   Nothing it did outlives the code.
2. **The evidence is complete.** Every task passed its checks, the black-box validation
   passed, and an independent review left nothing open.

So there are two mechanisms, and they answer different questions:

- **Gates** ask "is a score even meaningful here?" A change a revert does not undo, or
  one with a hole in its evidence, goes to a person whatever it scores.
- **The score** asks "how likely is this wrong, and how many people feel it before the
  revert?" It only decides among changes that passed every gate.

A single number alone would let a database migration hide behind a small diff. Gates
alone would send everything to a person.

No agent can remove a gate the script found or lower what it counted. The reviewer can
add findings, gates and points. A finding it raised leaves only by being fixed, or
withdrawn on evidence it checked; both still cost points and are printed.

## Gates

Any one sends the PR to a person. The score is still shown.

| Gate | Hit when | Why a score cannot cover it |
|---|---|---|
| Infrastructure | a container, IaC, CI/CD, platform (`railway.toml`, `fly.toml`, `vercel.json`, ...), web-server or `.env.example` file changes; or the code reads an environment variable whose name is nowhere in the base branch | someone has to change something outside the repo, and a revert does not change it back |
| Data | a migration, a `.sql` file, a schema file, anything under `prisma/` | a revert does not restore data |
| Secrets | an `.env`, key, certificate or credentials file is in the diff | once pushed it is exposed |
| Policy | `.agent/config.yml`, `.agent/fddd.yml`, `.agent/skills/`, `.agent/commands/`, `.agent/SPEC.md`, `.claude/`, a plugin's `SKILL.md` or manifest, `CODEOWNERS` | the PR changes the rules that judge it, this stage's switch included |
| Too large | more than 2500 production lines | one review cannot be trusted to cover it |
| Missing evidence | no feature folder; nothing changed; PRD not approved; `Validation.md` missing or not `pass`; fewer evidence folders in `validation/` than scenarios judged; a task that is neither `done` nor `abandoned`; a human checkpoint open | the premise of merging alone is that the checks ran and passed |
| PR state | CI failing, or still running when the wait ended; merge conflicts; a person requested changes or a required review is missing; the local branch is not the PR head | the verdict would be about something other than what merges |
| Review | a high finding not fixed; a finding the agents could not agree on; a medium finding agreed but still unfixed after the fix rounds; the review is incomplete; the reviewer found something a revert does not undo | the agents themselves say it is not settled |

Docs files do not trip the infrastructure and data gates; they do trip secrets and
policy. A file moved out of a gated place still trips its gate. Only a file's extension
makes it docs (`.md`, images, ...), never a folder name, so code in a `docs/` or `build/`
folder is counted and scanned as code.

## Score

Six groups, each capped, 100 in total. Size, evidence and product points come from
files the script reads. Review and application points come from the reviewer.

| Group | Max | Points |
|---|---|---|
| **Change size** | 15 | production lines changed (tests, docs, lockfiles and generated files not counted): up to 50 → 0, 150 → 2, 400 → 5, 800 → 8, 1500 → 11, more → 13. Production files: over 8 → 1, over 20 → 2 |
| **Sensitive surface** | 25 | the reviewer says the change touches the security boundary → 25; money → 25; a published contract file (OpenAPI, `.proto`, GraphQL) → 8; server endpoint code → 5; dependencies changed → 8 (any change to a manifest other than `package.json` counts as one), a `package.json` change that leaves its dependency blocks alone → 2, a lockfile alone → 3 |
| **Evidence gaps** | 20 | no CI checks on the PR → 6; each inconclusive scenario → 3 (max 9); each coverage gap → 2 (max 6); each validation fix round → 3 (max 6); each abandoned task → 4 (max 8); three or more failed attempts in the build → 3; production lines changed after the first review (review fixes, not covered by black-box validation): up to 20 → 2, 100 → 5, more → 10 |
| **Product uncertainty** | 10 | each `[ASSUMED]` in the PRD → 1 (max 5); the agent answered the product questions (`/to-feature` auto) → 2; the feature changes UI → 1; PRD `stakes`: `hobby` 0, `internal` 2, `launch` 5, not set 2 |
| **Review outcome** | 20 | per finding. Fixed in this stage: high 4, medium 2 (the earlier checks missed it). Withdrawn after discussion: high 8, medium 1 (a person may want to read why). Deferred: medium 8, low 1. Low left unfixed: 2 |
| **Application risk** | 10 | the reviewer's 0 to 10: what breaks, for whom, before a revert, if this is wrong and nobody caught it |

Security and money are scored, not gated, and only on the reviewer's word. File names
are a hint the reviewer has to answer: a path with `session` in it may be login code or
a chat session, and login code may sit in `middleware.ts`. A hint the reviewer dismissed
is printed in the comment with the reason. At 25 points, such a change merges alone only
if nearly everything else is clean.

## Threshold

`self_review.threshold`, default **40**. At or above it, a person reviews.

| Score | Reads as | With the default |
|---|---|---|
| 0–14 | low: small, well covered, isolated | merges |
| 15–39 | moderate: a normal feature with a few soft spots, each listed | merges |
| 40–69 | high: a sensitive area, a large change, or thin evidence | person |
| 70–100 | very high: several of those at once | person |

The default was set against worked cases: a 350-line feature with a new endpoint, three
assumptions, one coverage gap and one finding fixed in review lands near 27 and merges;
the same feature touching login code lands above 50; a 1300-line launch feature with a
deferred finding lands near 50; a 10-line change inside login code with every other
group clean lands at 27.

## Watching it before trusting it

`self_review.merge` is `auto` by default: a PR with no gate and a score under the
threshold merges. Set it to `never` to watch first. The stage then reviews, scores and
comments, and the comment says whether it would have merged. Compare its verdicts with
your own, move the threshold if they differ, then set `auto` again.

## What this does not do

- It does not make merged code safe to deploy. If a merge to the default branch deploys
  on its own, the gates are what stand between an agent and production: keep them.
- It does not watch the default branch after the merge, and reverts nothing.
- It trusts the local evidence files. A `Validation.md` that says `pass` is taken at
  its word, and the round and the first reviewed commit come from the last `Review.md`.
  An agent that edits those files can mislead it; the merge step scores again from
  scratch rather than read a verdict off disk, but it reads the same files.
