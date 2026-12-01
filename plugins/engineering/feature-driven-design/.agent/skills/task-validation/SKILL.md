---
name: task-validation
description: Author and execute comprehensive functional validation for spec-driven tasks (.agent feature tasks with validation.mode/checks). Use whenever writing a task's validation section, writing checks for a new feature/endpoint/UI change, or verifying that an implemented task actually works before marking it review/done. Trigger on "write validation checks", "verify the task", "is this task done", "validate the implementation", "feature verification", authoring tasks/NN-*.json files, or any moment where the alternative would be proving functionality via grep/text search. Grep is never proof that code works — this skill defines what is.
license: MIT
metadata:
  version: "1.0"
---

# Task Validation

`<plugin root>` is the fddd plugin's folder; this file is `<plugin root>/.agent/skills/task-validation/SKILL.md`.

Two jobs, one principle: **a check must exercise runtime behavior, not the presence of text.**

A grep proves someone typed something. It cannot prove an endpoint responds, a button
dispatches an action, a filter narrows results, or an error path returns the right status.
Text search is allowed only as a *supplement* (e.g. "confirm DEBUG_TRACE lines removed",
"env var documented in .env.example") — never as the primary evidence that a deliverable works.

Use half A when **writing** a task's `validation` section. Use half B when **executing**
those checks to decide if a task is `done`.

---

## A. Authoring validation checks

When writing `validation.checks` for a task (spec-driven `tasks/NN-<slug>.json`, or any
task/plan document), every deliverable that has runtime behavior gets checks that *invoke*
that behavior.

### 1. Pick the right tool per surface

| Surface | How to check |
|---|---|
| REST/HTTP endpoint, webhook | `curl` with a real payload; assert status + response body |
| gRPC endpoint | `grpcurl` (reflection or `-proto` flags) against the running server |
| GraphQL | `curl -X POST` with the query; assert data/errors shape |
| UI (page, button, form) | Open the real app in the browser; click through; assert visible result AND that the expected server action/endpoint fired (network tab or server logs) |
| DB side-effects | Read-only SQL after the action; assert the row/state change |
| Async work (queues, workflows, webhooks) | Trigger, then poll/observe the downstream effect with a timeout |
| Pure logic | Unit tests (`go test`, `vitest`, etc.) for the changed code and its blast radius (see B) — the one place where running tests alone is sufficient |
| Config/docs | Text checks are fine here — this is the supplement zone |

If a project skill exists for driving the browser or reading container logs, the check
should name it (e.g. "use the docker-logs two-snapshot workflow to confirm the handler
logged the request") rather than reinventing the mechanics.

### 2. Mandatory scenario coverage

For each behavioral deliverable, the check list must cover:

- **Happy path** — the primary use case, end to end, with realistic data.
- **Error paths** — invalid input, not-found, unauthorized/unauthenticated. At minimum
  one per category that the surface can actually produce.
- **Edge cases** — empty result sets, pagination boundaries, combined filters
  (intersection semantics), duplicate submissions, concurrent access where relevant.
  Think "what would a QA engineer try on day one".
- **Regression guard** — the adjacent behavior that must NOT change (legacy path,
  existing callers). One check that the old behavior is byte-identical when the new
  input is absent. Use the cheapest check that would catch the break: a unit or
  characterization test of the adjacent code, not an `expensive` suite. A feature's
  must-not-change suite runs where `to-engineering` places it, not in every task.

Not every task needs every row — a docs task has no error path. But when you skip a
category, it should be because the surface genuinely lacks it, not because writing the
check was inconvenient.

### 3. Decoupled backend/frontend checks

Back and front are validated independently, then together:

1. **Backend checks stand alone** — callable via curl/grpcurl/SQL without any UI. If the
   backend can only be validated through the frontend, that's a design smell worth flagging.
2. **Frontend checks confirm wiring** — the UI invokes the right endpoint with the right
   arguments and renders the response. The browser check is about integration, not about
   re-proving backend logic.
3. If the frontend surface covers all backend scenarios (happy + error + edge), a full
   browser pass may serve as the integration layer — but backend-only checks still exist
   so the two halves can be built and regressed independently.

### 4. Write checks as runnable, falsifiable statements

Each check is either a concrete command with an expected outcome, or an explicit
browser step sequence with an expected observation. Someone (or some agent) with zero
context must be able to run it and get an unambiguous pass/fail.

Bad (not falsifiable / text-search-as-proof):
```
"grep -r 'WalletFilter' go/backend/  # filter struct exists"
"verify search works"
```

Good:
```
"grpcurl -d '{\"filter\":{\"lastName\":\"doe\",\"phoneNumber\":\"+40\"}}' localhost:8443 admin.v1.AdminService/ListWallets → only wallets matching BOTH; response wallets all have last name 'doe'"
"grpcurl -d '{\"filter\":{\"email\":\"nonexistent@x.y\"}}' ... → empty wallets list AND (docker-logs since-snapshot) no wallets SQL query logged for the request"
"Browser: admin UI → Users → enter last name 'doe' + phone '+40' → submit → table shows only matching users; network tab shows one ListWallets call carrying both filter fields"
"Legacy guard: request with only the old `search` field (no filter) → response identical to pre-change behavior"
```

**Mark what a check costs.** A check that takes over 30 seconds starts with its cost
class and its usual run time, so whoever plans and runs it can budget:

| Class | Run time | Where it runs |
|---|---|---|
| `fast` (no prefix) | under 30 s | anywhere, including the edit-test loop |
| `[slow ~N min]` | 30 s to 2 min | once the narrow check passes, then before done |
| `[expensive ~N min]` | over 2 min | the baseline and before done, scoped to the task's own scenarios (see B) |

Take the run times from the repo's `## Testing` section in `docs/architecture.md`. When
it has none, measure the first run, write the time into the check, and propose the
numbers for that section through `self-improve`.

Make each acceptance criterion's check selectable on its own: one test name, tag or
filter per criterion (e.g. an e2e tag `@AC-12`), never only a tag shared by the whole
feature. Without that, the narrowest run that proves one criterion is the whole suite.

### 5. Choosing `validation.mode`

`automatable` only if EVERY check is something an agent can run and self-judge —
including browser checks if a browser-automation tool is available. Anything needing
human aesthetic/product judgment ("does the copy read well") → `human`. When in doubt,
`human`: one extra review pause beats a self-certified broken feature.

---

## B. Executing validation (before marking a task done)

### The before/after protocol

Run the scenario sequence twice — once before implementing, once after — so the diff in
behavior (and in logs) is the evidence.

1. **BEFORE implementation**: capture a timestamp anchor. Run the happy-path scenario
   against the current code and record what happens (404? missing button? old behavior?).
   This is your baseline and proves the checks actually discriminate. Run only the
   scenarios for this task's criteria, not the whole tag or suite they sit in. Take it
   before your first edit: when the running app picks up edits live (bind-mounted
   source, hot reload, file watchers), a baseline taken after an edit runs half-changed
   code and proves nothing, so don't run one then.
2. **Implement.**
3. **AFTER implementation**: new timestamp anchor. Run the *same* sequence. Capture logs
   only from that anchor to the end of the sequence — nothing before, nothing after.
   If a docker-logs / log-capture skill exists in the environment, use its snapshot
   workflow; otherwise `docker compose logs --since=<anchor>` or the platform equivalent.
4. Compare: the new behavior appears, the baseline failure is gone, and no new
   errors/warnings surfaced in the log window.

Never read logs unbounded. The window is anchor → end-of-sequence, and only the
containers/services involved in the flow.

### Scope the test run to the blast radius

Running the whole test suite after every change wastes time and compute. Run the tests
that cover what the change can affect, and go looking for that area yourself: it is
wider than the files you edited.

1. **Map the blast radius before running anything.** Start from the changed code and
   follow it outward:
   - callers of every function, method, endpoint or component you changed
   - code that consumes a type, schema, event, message or API response you changed
   - modules yours calls into, when you changed how it calls them (arguments, order,
     error handling)
   - shared state the change reads or writes: DB tables, caches, config, env vars
   Search the codebase for each one (references, imports, route and event names). Do not
   stop at the edited files.
2. **Run those tests:** the changed code's own tests plus the tests of every module on
   the map. Name the map and the commands in the evidence, so a reviewer can see what
   was covered and what was not.
3. **Run the full suite once, before marking the task done, only when the change reaches
   code most of the codebase depends on:** a shared module or utility, a base class or
   shared type, config, schema or migrations, build setup or dependencies. Otherwise
   don't. "Full suite" here means the `fast` and `slow` tiers. An `expensive` suite
   (browser end-to-end, load) is not a stand-in for it.
4. **Never run the full suite in an edit-test loop.** While iterating, run the narrowest
   test that shows the change works; widen to the blast radius once it passes. When an
   `expensive` check fails, fix and re-run only the failing scenario. Its full selection
   runs once more at the end, and that run is the AFTER run of the before/after
   protocol, not an extra one.
5. **Run an `expensive` suite outside this task's own scenarios only when the map reaches
   code that suite exercises,** and name that code in the evidence. A feature's
   must-not-change suite otherwise runs in task 01 (baseline) and `NN-revalidate-feature`
   only.

`NN-revalidate-feature` runs the full suite for the whole feature, `expensive` tiers
included, so a regression outside the map is caught there and reopens the task that
caused it.

### Long-running checks: one wait, no polling

A check that runs longer than about two minutes runs as a background job that writes
its output and exit code to a log in the feature's `reports/`. Wait for it with the
harness's completion signal: one wait per job (in Claude Code: start it with
`run_in_background` and act on its completion notification). Don't loop over short sleeps and
greps of the log: every poll costs a turn and resends the whole context, and the result
arrives no sooner. If the harness has no completion signal, make one blocking call
with a timeout longer than the check's usual run time. Do other work on the task while
it runs, as long as that work does not change what the check is testing.

Record each `slow` or `expensive` check's real run time in the evidence, so the
`## Testing` numbers stay true.

### Parallel runs

Run a suite in parallel only with the flag and settings the repo's `## Testing` section
documents as safe. Unique test data does not prove that scenarios are isolated: they
may still share a ledger, seed data, rate limits or a mock's state. If nothing is
documented and the suite is `expensive`, you may measure once on unchanged code: the
same selection serially and in parallel, with identical results on repeated runs.
Propose the flag through `self-improve` and stay serial for this feature. A
before/after comparison always uses the same settings for both runs.

### Timing checks

Measure a timing criterion exactly as it says: the number of runs, the statistic, the
discarded warm-up runs, the same machine and data. Record every run, not only the
summary. Stop when a result misses the limit by less than the spread the base showed,
or when the check fails a second time. Report the numbers and what they mean. Don't
re-run the check, or a whole revalidation, hoping for a better number. In manual mode
the user chooses: accept it unmet, change the limit, or investigate. In auto mode the
decider chooses and logs it, as `<plugin root>/.agent/skills/auto-mode.md` says.

### UI validation is a real browser, always

For any task touching UI: open the application, click the actual buttons, submit the
actual forms. Assert three layers:

1. **Visual** — the element exists, states render (loading, success, error, empty).
2. **Wiring** — the click fired the expected request (network inspection or server log
   correlation via the timestamp window).
3. **Server** — the endpoint executed the expected logic (log lines, DB state).

Rendering a component in isolation or grepping the route file does not substitute for this.

**Which browser.** Prefer Playwright CLI (`playwright-cli`, npm `@playwright/cli`): it runs
headless by default, so it does not take the user's screen, starts with no sign-ins, and
records video (`video-start` / `video-stop`). Give each tester its own named session
(`playwright-cli -s=<scenario-id> ...`): each session is its own browser, so testers can
run in parallel. Read the page with `snapshot` and act on its refs. Use the user's own
browser (for example Claude in Chrome) only when the check needs a sign-in the user holds
there. Headless is still a real browser: real clicks and typing, the same three layers.
Close each session when its check ends (`playwright-cli -s=<scenario-id> close`).

**Browser setup.** Check before the first browser step, not halfway through a check:

1. `playwright-cli --version`. Not found: `npx --no-install playwright --version`; at
   Playwright 1.59 or newer, the project's own copy works: write `npx playwright cli`
   wherever this skill says `playwright-cli`.
2. Neither found: ask the user to approve `npm install -g @playwright/cli@latest` (needs
   Node.js 20+). Never install without that yes; auto mode does not install either.
3. `open` fails because no browser is installed: with the same yes, run
   `playwright-cli install-browser chromium` (add `--with-deps` on Linux).
4. For the walkthrough GIF, `ffmpeg -version`. Missing: ask to install it (`brew install
   ffmpeg` on macOS, `sudo apt-get install ffmpeg` on Debian/Ubuntu). Without it, commit
   the `.webm` and say in `evidence.md` that it does not play inline in the PR.

No Playwright CLI and no yes: use the browser tool the session has, run browser checks
one at a time (one shared browser is not isolated), and say so in the evidence.

### Evidence, not assertions

The task record (or your report) must contain the *actual* outputs: the curl/grpcurl
response snippet, the log lines from the window, the observed UI state. "Ran the checks,
all pass ✓" with no artifacts is not validation. If a check can't be run (env down,
missing fixture), say so explicitly and leave the task in `review` — don't mark it done
on partial evidence.

### Outcome rules

- All checks pass with evidence → `done` (if mode `automatable`) or `review` (if `human`).
- Any check fails → task stays `in_progress`; record the failure (in spec-driven repos,
  a `failed_attempts` entry) and fix or escalate. Never weaken a check to make it pass —
  if a check was genuinely wrong, correct it and note why.

---

## Quick self-audit before finishing

- Would every check fail on the pre-implementation code? (If a check passes both before
  and after, it verifies nothing.)
- Can each check be run by a cold agent with no conversation context?
- Is there at least one error-path and one edge-case check per behavioral surface?
- Did the UI get a real browser pass with server-side correlation?
- Is any check a grep standing in for behavior? Replace it.
- Does every check over 30 s carry its cost class, and does each criterion's check run
  only its own scenarios?
