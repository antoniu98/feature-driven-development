---
name: to-self-review-merge
manual_only: true
disable-model-invocation: true
argument-hint: "[<PR number> | <0NNN-slug>] [--dry-run]"
allowed-tools: Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/risk_score.py *)
description: "MANUAL INVOCATION ONLY. Do not load or use this skill unless the user explicitly types the slash command /to-self-review-merge or names this skill by name. Never trigger it automatically from a request to review, approve or merge something. When explicitly invoked, it reviews the pull request of a built Feature-Driven-Design feature: a reviewer that did not build it reads the diff, settles each finding with an architect and a product owner agent, and a script turns the facts and the settled findings into a risk score from 0 to 100. The verdict is posted on the PR. Below the threshold and with no gate it merges, when the config allows; otherwise it tells the user what needs their review and why."
---

# `to-self-review-merge`

The last stage of a feature: review the pull request, score its risk, and merge it or
hand it to a person. A PR merges without a person only when being wrong is cheap: a
revert would fully undo it, and the evidence that it works is complete.

**Invocation:** on demand only, via `/to-self-review-merge`. If you are reading this
without the user having explicitly asked for it, stop and handle their request normally.

User arguments (may be empty): $ARGUMENTS

## Who does what

| Role | Default agent | Reads | Writes |
|---|---|---|---|
| Orchestrator | this session | this file | `review/pr.json`, `review/facts.json`, the briefs; one commit of the issue files the reviewer parked |
| Reviewer | opus, high effort (`agents.review`) | `${CLAUDE_SKILL_DIR}/references/reviewer.md` | `review/findings.json`, `review/notes.md`, a parked issue in `.agent/issues/` for a problem the PR did not cause |
| Architect | `agents.engineering` | `${CLAUDE_SKILL_DIR}/references/respondent.md` | a reply |
| Product owner | `agents.product` | the same file | a reply |
| Scorer | `scripts/risk_score.py` | git, the feature folder, the PR | `Review.md`, `review/comment.md` |

In this file `F` is the feature folder, `.agent/features/0NNN-<slug>`, in the target
repo. `Review.md` and `review/` are inside it: `F/Review.md`, `F/review/`. Every command
runs from the repo root, so every path in a command starts with `F`. `SCORE` means
`python3 ${CLAUDE_SKILL_DIR}/scripts/risk_score.py`.

Three rules hold the stage together:

- **The reviewer did not build the feature.** Always a new agent. Never the session or
  agent that wrote the code, the tasks or a decision in `Decisions.md`.
- **Agents judge, the script counts.** No agent computes or states the score or the
  verdict. `SCORE` does, from facts it reads itself and the findings file. The comment
  is the file the script wrote, posted as it is.
- **Judgement can only add risk.** No agent can remove a gate the script found or lower
  what it counted. The reviewer can add findings, gates and points. A finding it raised
  leaves only by being fixed, or withdrawn on evidence it checked, and both still cost
  points and are printed. The gates and weights are in
  `${CLAUDE_SKILL_DIR}/references/risk-model.md`.

**Config first.** Before step 1, read the saved `.agent/config.yml` fresh, as
`<plugin root>/.agent/skills/config.md` says (the plugin root is `${CLAUDE_SKILL_DIR}/../..`),
and obey it. Read it again before steps 5 and 7. Never read the `.agent/config.draft.yml` draft.

## 1. Check the gate

1. **Find the PR.** A PR number: use it. A `0NNN-slug`: `gh pr list --head
   <git.branch_prefix><0NNN-slug> --json number`. Nothing: `gh pr view --json number` for
   the current branch.
2. **Find the feature folder `F`.** The `0NNN-slug` argument, else the `0NNN-slug` in the
   PR's branch name, else the one folder under `.agent/features/` that the diff changes.
3. Refuse when the PR is closed or merged, or no feature folder is found: this stage
   judges a change against its PRD, tasks and validation, and has nothing to say without
   them.
4. **Be where the evidence is.** `Validation.md` and the task evidence are local files,
   not committed. Run in the checkout or worktree that built the feature, on the PR's
   branch, with nothing uncommitted outside `F` and `.agent/issues/`. The local `HEAD`
   must be the PR's head commit: if not, stop and say which of push or pull is needed.
5. Create `F/review/`. Write the PR's state and fetch its base:
   `gh pr view <n> --json number,headRefOid,baseRefName,isDraft,mergeable,reviewDecision,statusCheckRollup > F/review/pr.json`,
   then `git fetch origin <baseRefName>`. `BASE` below is `origin/<baseRefName>`.

**`--dry-run`,** or there is no PR and the user asks for a review anyway: nothing is
posted and nothing is merged; `F/Review.md` is still written. `BASE` is the default
branch (`gh repo view --json defaultBranchRef`, or `origin/HEAD`). Leave `--pr` out of
every `SCORE` command, and skip steps 6 and 7.

## 2. Collect the facts

```
SCORE --base BASE --feature F --pr F/review/pr.json > F/review/facts.json
```

Its verdict is `preliminary`. It lists the gates already hit, the factors, and
`surface_hints`: files whose path suggests login or money code.

A gate here does not end the run. The review still happens, because a person who has to
look at the PR is helped most by a review that tells them where.

## 3. Review

**Round 1** (no `F/Review.md` yet, or the user asked to start over): spawn the reviewer
with the path to `reviewer.md`, the repo, `F`, `BASE`, the head commit,
`F/review/facts.json`, and the task **"review"**. It writes `F/review/findings.json`.

**A later round** (`F/Review.md` exists and its `head` is not the PR's head: fixes were
pushed): the task is **"check the fixes"**, with the same paths, the existing
`findings.json`, and the old and new head commits. Use the same reviewer agent when the
harness can continue it (`SendMessage`), else a new one.

## 4. Settle the findings

Every finding of severity high or medium is answered by one respondent: the architect
for how the feature is built, the product owner for what it does. The reviewer names
which, in the finding's `owner`. Spawn only the respondents that have a finding to
answer. With none, go to step 5.

1. Send each respondent the path to `respondent.md`, its role, the repo, `F`, and its
   findings copied from `findings.json`. Nothing else.
2. Send each reply back to the reviewer, word for word, with the task **"answer a
   reply"**. The reviewer updates each finding's `outcome` in `findings.json`, or
   answers back.
3. Repeat for the findings still `disputed` where the reviewer answered back,
   `self_review.discussion_rounds` rounds at most (3 by default). Continue the same agents
   when the harness can; otherwise start new ones with the same files and the exchange
   so far.
4. A finding with no agreement after the last round stays `disputed`. Do not settle it
   yourself, and do not ask for one more round: a person decides.

You carry messages. You never rewrite a finding, argue a side or edit `findings.json`.

## 5. Score

**First, commit what the reviewer parked.** A parked issue is a file in
`.agent/issues/` that only exists in this checkout. Left there, it is lost when the
worktree goes. So, when the reviewer reported an issue file it created or added a
`Seen again` line to:

1. Only when `git.commit` and `git.push` are not `never`, and this is not a dry run.
   Otherwise leave the files and say in step 8 that they are uncommitted.
2. Stage those files and nothing else: `git add -- <each issue file the reviewer named>`.
   Refuse a path that is not `.agent/issues/<name>.md`.
3. `git commit -m "chore(issues): park <n> found in review of <0NNN-slug>"`, then
   `git push`. Never `--force`.

The head commit is now newer than the one the reviewer read. That is fine and needs no
new review: `SCORE` accepts a `reviewed_sha` that is behind the head only when every
commit since touches nothing but `.agent/issues/*.md`, and refuses anything else. The
push starts CI again, so the next verdict may be `wait`.

**Then score.** Refresh `F/review/pr.json` (the command in step 1), then:

```
SCORE --base BASE --feature F --pr F/review/pr.json --review F/review/findings.json \
      --threshold <self_review.threshold> --out F/Review.md > F/review/result.json
```

Exit code 2 means the findings file is malformed or is for another commit: send the
script's message to the reviewer, and run the command again.

Then send the reviewer `F/review/result.json` with the task **"write the notes"**. It
writes `F/review/notes.md`. Run the same command again with `--notes F/review/notes.md`
added. That writes the final `F/Review.md` and `F/review/comment.md`. Scoring the same
commit again does not add a round: a round is a commit reviewed.

The verdict is the `verdict` field the script printed. Never take it from anywhere else.

| Verdict | Meaning | Next |
|---|---|---|
| `changes_requested` | the reviewer and a respondent agree something must be fixed | step 6, then stop |
| `human_review` | a gate was hit, or the score is at or above the threshold | step 6, then step 8 |
| `wait` | CI is still running, or GitHub has not yet said whether the PR can merge | `gh pr checks <n> --watch`, 20 minutes at most, then refresh `pr.json` and score again. Still `wait`: score once more with `--ci-timed-out`, which gives `human_review` |
| `merge` | no gate, score under the threshold, CI green | step 6, then step 7 |

## 6. Post the verdict

Post the file as it is: `gh pr comment <n> --body-file F/review/comment.md`. One comment
per round; earlier comments stay as the record.

`changes_requested` ends this command here. It fixes nothing and reopens no task: show
the user each finding under the comment's `To fix`, with the task that owns it. Fixing
is the user's call, or `/to-feature`'s when it runs this as its last phase. Run the
command again on the new commit for the next round.

## 7. Merge

Only when all of these hold. If one does not, skip the merge and say which:

- `self_review.merge` is `auto` in the saved config, read again now. That is the
  default. With `never` the stage ends at the comment: its verdict says the PR was safe
  to merge, and the user merges. That is how to watch the stage before trusting it.
- the user did not say otherwise in the invocation
- **scored again, now:** refresh `F/review/pr.json`, run the step 5 command with
  `--notes` once more, and read `verdict` from what it prints. It is `merge`, and its
  `head` is the PR's `headRefOid`. A `Review.md` that says `merge` is not enough: it is
  a file, and things may have changed since it was written.

Then:

1. `gh pr ready <n>` if the PR is a draft. The flow opens drafts by default
   (`git.pr_draft`), and `self_review.merge: auto` is the user's word that such a PR
   may merge.
2. `gh pr merge <n> --<self_review.merge_method> --match-head-commit <head>`. The commit
   check makes GitHub refuse if anything was pushed after the review.
3. Never `--admin`, never `--auto`, never a force push, never a change to branch
   protection. If GitHub refuses the merge, report its message and stop: the refusal is
   a rule someone set.
4. Do not delete the branch or the worktree. Say they are left over.

## 8. Report

Show the user, from `F/Review.md`, not from memory:

- the verdict, the score against the threshold, and the PR link
- **when a person must review:** the notes' `What needs your review` section in full.
  It is the reason this stage exists: what could go wrong, where to look, and what only
  they can decide
- the reviewer's `Thoughts on the change`
- findings fixed, deferred and disputed, and what was merged or why it was not
- issues the reviewer parked: each file in `.agent/issues/`, and whether it was committed
  to the PR's branch or left uncommitted (and why)

## When `/to-feature` runs this

It is the last phase, after the PR is open. Two things differ:

- **`changes_requested` gets fixed.** In auto mode, reopen the task that owns each
  finding, as `to-engineering` describes for revalidation, with the `failed_attempts`
  entry tagged `review`. The build agent gets the finding's title, `where` and
  `expected`, nothing else. When `NN-revalidate-feature` passes again, reopen
  `NN-capture-evidence` if a fix changed UI and run it, then commit and push
  as the git config allows, and run this stage again from step 1. In manual mode, show
  the findings and ask which to fix.
- **`self_review.fix_rounds` fix rounds at most** (2 by default). Round 1 is the first
  review; each later round checks a fix. When `round` in the script's output is
  `fix_rounds + 1`, add `--final` to `SCORE`: a finding still not fixed is then scored
  as open, which sends the PR to a person. With `fix_rounds: 0` nothing is fixed: add
  `--final` on round 1.
