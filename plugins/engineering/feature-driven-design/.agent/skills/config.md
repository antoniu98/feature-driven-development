# config

User preferences for the Feature-Driven-Design commands. A command that names a key below
reads it before it would ask the user or fall back to a hardcoded behaviour.

## When to read it

At the start of every operation (every command and skill of this plugin), read the saved
files fresh. Do not rely on what you read earlier in the conversation: the user may have
saved a change since. In a run that spans phases or tasks (`/to-feature`, auto mode,
`continue_task`), read it again at the start of each phase and each task. Never read
`.agent/config.draft.yml`: it is an unsaved edit and has no effect until the user saves
it with `/fdd-config`.

## Version check

The process (this file, the spec, the commands, the templates) lives only in the plugin,
at `<plugin root>/.agent/`; `<plugin root>` is the folder two levels above the one
holding this file. The repo holds data, and `.agent/fddd.yml` in the target
repo records which shape of data it follows: `data_version: N`. Every time you read the
config, also read that file and the frontmatter of `<plugin root>/.agent/SPEC.md`
(`spec_version`, `min_data_version`), then apply the first rule that matches:

- **The target has `.agent/templates/` and `.claude-plugin/plugin.json`**: it is the
  template repo itself. Skip the check.
- **No `.agent/fddd.yml`, but `.agent/SPEC.md` exists.** Stop: "this repo was onboarded
  by an fddd release older than 26 and still holds old copies of the process; run
  `/onboard_repo` once to migrate it."
- **No `.agent/fddd.yml` and no `.agent/SPEC.md`.** Stop: "this repo is not set up for
  fddd; run `/onboard_repo`."
- **`data_version` missing or not a whole number.** Stop: "`.agent/fddd.yml` has no
  readable `data_version`; run `/onboard_repo`."
- **`data_version` below `min_data_version`.** Stop: "this repo's data is at N, this fddd
  needs M or later; run `/onboard_repo` to migrate it."
- **`data_version` above `spec_version`.** Stop: "this repo was migrated by a newer fddd
  (N); update the plugin, or restart this session if it is already updated." A session
  keeps the version it started with, so this is how a session that is still running finds
  out that another one migrated the repo.
- **Otherwise** go on.

A file under `<plugin root>` that cannot be read, at any point of a run, means the version
this session loaded was cleaned up after an update (Claude Code removes an old version 14
days after the update): stop and tell the user to restart the session.

A stop ends the whole run, not only the current phase or task. The task about to start is
not moved to `in_progress`; every task keeps the status it had, and the summary says in
one line why the run stopped. Only `onboard_repo` skips this check: it is the command that
writes the stamp, and nothing else ever writes `.agent/fddd.yml`. `/fdd-config` obeys it
too, because it rewrites `config.yml` from its own version's template.

## Where it lives

First hit wins, per key:

1. a flag on the command (`--auto`, `--manual`)
2. `.agent/config.local.yml` in the target repo: personal, gitignored
3. `.agent/config.yml` in the target repo: shared, committed
4. `~/.config/fddd/config.yml`: the user's own defaults for every repo
5. the default in `<plugin root>/.agent/templates/config.yml`

Missing files are skipped. A missing key, an unknown key or a value outside the list
below is ignored with its default, and named to the user in one line. Never write to a
config file except to scaffold it (`onboard_repo`) or through `/fdd-config` when the user asks.

## Keys

| Key | Values (default first) | Read by |
|---|---|---|
| `mode` | `ask`, `manual`, `auto` | to-feature, to-engineering, continue_task, to-validate. Not `ask` = skip the mode question. A resumed auto run keeps auto |
| `git.worktree` | `always`, `ask`, `never` | to-feature, to-engineering, continue_task |
| `git.worktree_dir`, `git.branch_prefix` | `~/dev/personal/worktrees`, `feat/` | same. `~` is the home folder; a relative path is inside the repo |
| `git.commit` | `on_complete`, `per_task`, `never` | continue_task, auto-mode, to-feature, to-self-review-merge (parked issues only) |
| `git.push` | `on_complete`, `never` | to-feature, continue_task, to-self-review-merge (parked issues only) |
| `git.pr` | `on_complete`, `ask`, `never` | to-feature, continue_task |
| `git.pr_draft` | `true`, `false` | same |
| `validation.run` | `always`, `ask`, `never` | to-feature phase 5 |
| `self_review.run` | `always`, `ask`, `never` | to-feature phase 7. Runs only when a PR is open |
| `self_review.merge` | `auto`, `never` | to-self-review-merge |
| `self_review.threshold` | `40`, `20`, `30`, `50`, `60` | to-self-review-merge. A risk score at or above it goes to a person |
| `self_review.merge_method` | `squash`, `merge`, `rebase` | to-self-review-merge |
| `self_review.discussion_rounds` | `3`, `1` to `5` | to-self-review-merge. Exchanges between the reviewer and a respondent before a finding is disputed |
| `self_review.fix_rounds` | `2`, `0` to `4` | to-feature phase 7. Fix-and-review-again rounds before what is unfixed goes to a person |
| `product.run_validation` | `false`, `true` | to-product-enforcement |
| `agents.<phase>.model`, `.effort` | see the template | to-feature, to-validate, to-self-review-merge (`agents.review`) |

## How the git keys behave

- **Worktree.** Once, when a feature starts (to-feature phase 1, or to-engineering /
  continue_task when no worktree is in use): `ask` asks; `always` creates it. Run
  `git worktree add <worktree_dir>/<repo>-<0NNN-slug> -b <branch_prefix><0NNN-slug>` from
  the repo root and do every phase there. `<repo>` is the name of the repo's own folder
  (of the main checkout, not of a worktree), so two repos sharing one `worktree_dir`
  never take the same folder. Already inside a worktree or on a feature branch: use it,
  create nothing. Not a git repo or the command fails: say so and carry on in place,
  with one exception. On the default branch with `git.commit` not `never`, stop instead:
  a feature is never committed to the default branch.
- **Commit.** `never`: nothing is committed. `per_task` commits when a
  task reaches `done`, `on_complete` once when the feature is complete. Stage only what
  the feature changed, message `feat(<capability>): <feature title>` or
  `feat(<capability>): <task title>`. Without `git.push` nothing is pushed.
  `/to-self-review-merge` commits one thing under the same key: an issue file its reviewer
  parked, as `chore(issues): ...`, and pushes it when `git.push` allows.
- **Push.** `never`: nothing is pushed. `on_complete` pushes the feature
  branch once, when the feature is complete and `commit` is not `never`. Never to the
  default branch, never with `--force`.
- **PR.** Only when the feature is complete, the validation phase has not failed, and
  `commit` and `push` are not `never` (otherwise skip and log why). `ask` asks first.
  Before opening it, run `python3 <plugin root>/skills/to-engineering/scripts/pr_evidence.py
  --feature <feature> --base <default branch>` after the push. Exit 1 means the UI
  changed without visual proof, or `evidence.md` does not match its files: open no PR,
  log what it printed, and tell the user to run
  `NN-capture-evidence` (adding it with `/to-engineering --update` when the plan has none),
  commit and push, then open the PR. Never edit the evidence to pass the check. Open
  the PR with `gh pr create` (add `--draft` when `pr_draft`), titled with the
  feature title. Body: the PRD's problem in two lines, tasks done and stuck, the
  `Validation.md` result when validation ran, in a few lines (what ran, the result, what
  was not checked), the `## Human checkpoints` still open, the path to `Decisions.md`,
  and last the script's output as printed: `## Visual proof` is `evidence.md` (what was
  tested, a numbered list of files with what each shows, `Not shown:`) with the
  screenshots and recording below it in walk order. Report the PR link.
- **Merge.** Only `/to-self-review-merge` merges a PR, only while `self_review.merge` is
  `auto` (the default), and only when its verdict is `merge`: no gate hit and a risk score
  under `self_review.threshold`. With `never` the stage reviews, scores and comments, and
  the user merges. A run opens no PR unless `git.commit`, `git.push` and `git.pr` allow
  it, so with one of those at `never` nothing is reviewed or merged. A PR that changes `.agent/config.yml` never merges itself. Never with
  `--admin`, never around branch protection.
- **Auto mode.** `auto-mode.md` never commits, pushes or merges. The user's `git.commit`,
  `git.push`, `git.pr` and `self_review.merge` keys are the one permission that lifts it,
  only as described here. Never force-push, never push to the default branch.
- The user's own words in the invocation beat any of these keys.
