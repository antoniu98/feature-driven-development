# Requirements and acceptance criteria an agent can loop on

The acceptance criteria are the stop condition of whatever builds this feature. An
orchestrator keeps going until each one passes, so each one has to answer a single
question without a human in the room: *did it pass?* The test from OpenSpec is the right
one — **could a tester who has never seen the code tell whether it passed?**

## Requirement vs criterion

| | Functional requirement (FR) | Acceptance criterion (AC) |
|---|---|---|
| Says | the rule, in general | one concrete check that proves the rule |
| Grammar | EARS — one "shall" | Given / When / Then, or a Rule, plus Verify and Expected |
| Data | general ("an expired invite") | specific ("an invite created 8 days ago") |
| Count | one behaviour each | one or more per FR; failure paths get their own |

Every US, FR and NFR is covered by at least one AC. Every AC covers at least one of them.
`scripts/check_prd.py` enforces both directions.

## EARS for requirements

From Alistair Mavin's Easy Approach to Requirements Syntax. One trigger, one response,
one "shall" per line. Clause order: *While* <state>, *when* <trigger>, the <system>
*shall* <response>.

| Pattern | Template | Example |
|---|---|---|
| Ubiquitous | The <system> shall <response>. | The export shall include every column visible in the table. |
| Event | When <trigger>, the <system> shall <response>. | When an admin removes a member, the system shall revoke that member's active sessions. |
| State | While <state>, the <system> shall <response>. | While a workspace is in read-only mode, the system shall disable every edit control. |
| Unwanted | If <condition>, then the <system> shall <response>. | If an invite link is older than 7 days, then the system shall refuse it with "This invite has expired". |
| Optional | Where <feature or config>, the <system> shall <response>. | Where SSO is enabled, the system shall hide the password field. |
| Regression | The <system> shall continue to <existing behaviour>. | The system shall continue to send the weekly digest to removed members' former managers. |

The **unwanted** pattern is the one drafts forget. Every input, permission and external
call usually needs one.

## The criterion block

```markdown
#### AC-4 — Expired invite is refused
- **Covers:** US-2, FR-3
- **Given:** an invite for anna@example.com created 8 days ago
- **When:** Anna opens the invite link while signed out
- **Then:** the page shows "This invite has expired" and a "Request a new invite" button
- **Verify (browser):** open /invite/<token-of-that-invite> in a fresh session
- **Expected:** heading text is exactly "This invite has expired"; URL is unchanged; the
  memberships table has no row for anna@example.com
- **Verified by:** agent
```

| Field | Rule |
|---|---|
| Given | A reproducible starting state with concrete data. If the data can't be created by the agent, the Verification environment must say how to get it. |
| When | One action or event. Two actions mean two criteria, or a flow test that says so. |
| Then | Something observable from outside: UI text, URL, HTTP status and body field, a file, an emitted event, an exit code. A database row only when persisting is the behaviour itself — otherwise put data checks in Expected as supporting evidence. Never an internal call. |
| Rule | Instead of Given/When/Then, for a property over many inputs: "For any cart where every item is out of stock, checkout is disabled." Maps to a property-based test. |
| Verify (method) | `test` (automated test to write or run), `command` (CLI with expected output), `browser` (steps a browser agent performs), `query` (database or analytics query), `manual` (human judgement). Prefer test and command; they re-run for free on every loop. |
| Expected | The exact observation that means pass — values, copy, status codes, counts. If two people could disagree about whether it passed, it is not done. A rule with boundaries gets a small table of example inputs and outputs (0, 1, max, max + 1). |
| Verified by | `agent` or `human`. `manual` always means human. |

## Coverage: what each story needs

Walk this list per story. Not every line applies; the ones that do get a criterion.

- the happy path, with realistic data
- each validation rule, at the boundary: 0, 1, the maximum, the maximum + 1
- empty state, and the first-use state
- permission denied — the persona without access tries it
- the action repeated: double submit, retry after failure, already-in-target-state
- concurrency, when two actors can touch the same thing
- the external dependency failing or timing out
- every **Must not change** FR, re-checked on the final build
- the analytics or log event that makes a success metric measurable

The case the user would be most upset to see broken must be named in a criterion
(OpenSpec's rule). Ask yourself which one it is before calling the list complete.

Keep the count proportional. Format or data rules that one fixture checks together — a
golden file, a schema — may share a single criterion that covers them all; rules with
different triggers or outcomes may not. As a rough guide, a few days of appetite needs
up to about 20 criteria and a week or two up to about 35; well beyond that usually means
requirements that restate each other, checks split finer than the fixtures that run
them, or a PRD that should be two. A reviewer who has to read 700 lines reviews none
of them.

## Vague → verifiable

Vague words are where agents and reviewers silently disagree. The checker rejects these in
requirements and criteria (quoted UI copy and code spans are exempt): fast, quick(ly),
slow, easy, simple, intuitive, user-friendly, seamless, robust, graceful(ly), properly,
correctly, appropriate(ly), reasonable, efficient, scalable, flexible, smooth, nice,
modern, optimal, optimise / minimise / maximise, significant(ly), acceptable, adequate,
securely, as needed, if possible, such as, and/or, etc, handles edge cases, works well.

Also avoid "shall support X" — Karl Wiegers's example of an unverifiable verb. Say what
the system does with X: accepts it, displays it, converts it, refuses it above a limit.

| Vague | Verifiable |
|---|---|
| The page loads fast. | NFR: p95 server response for `GET /reports` ≤ 400 ms with 10,000 rows, measured by the load script in the Verification environment. |
| Search is intuitive. | Agent: when a user types ≥ 3 characters of a document title, the results list shows that document within 500 ms, title matches ranked above body matches. Human checkpoint: 3 first-time users each find a named document in ≤ 2 interactions. |
| Handle errors gracefully. | If the payment provider returns 5xx or times out after 10 s, then the system shall keep the cart, show "Payment didn't go through — you haven't been charged", and log `payment_failed` with the provider status. |
| Users can export their data. | When a user clicks "Export CSV", the system shall download `transactions-YYYY-MM-DD.csv` with one row per transaction in the current filter and the columns date, description, amount, currency, status. |
| It should be secure. | If a user requests another workspace's report by ID, then the system shall return 404 and no report data (tested with two seeded workspaces). |
| Make it accessible. | The new dialog has zero serious or critical axe-core violations, is fully operable by keyboard, and returns focus to the trigger on close. |
| Support large files. | Uploads up to 2 GB succeed; a 2 GB + 1 byte upload is refused before transfer with "Files must be 2 GB or smaller". |
| Improve onboarding. | Not a requirement — a goal. Becomes a success metric (activation rate from 31 % to 40 % in 60 days) plus concrete FRs for the change being made. |

**A timing criterion names how it is measured:** how many runs, which statistic
(median, p95), warm-up runs that are discarded, and the machine and data it runs on.
It also names the spread between runs, measured on the base branch before the work
starts. A limit closer to the base's value than that spread cannot be verified: widen
the margin, add runs, or measure something steadier.

## Proving something did not change

A must-not-change criterion needs a baseline from before the change, or it proves
nothing:

- **Existing tests cover it** → Verify names them; Expected is "pass, unmodified". They
  must pass before the work starts and after it ends.
- **No tests cover it** → the first task writes a characterization test against the
  unchanged code — real inputs, assertions on real outputs — and it stays green
  throughout. A snapshot recorded after the change is not a baseline.
- **Output comparison** → capture the output on the base branch, then on the final
  build, and compare field by field, naming the fields that may legitimately differ
  (timestamps, IDs).

## Turning human checks into agent checks

A criterion only a human can judge stalls an unattended loop. Before marking one
`human`, look for an observable proxy and split it:

- "looks right" → layout and tokens checked by the agent; overall visual sign-off a human
  checkpoint with a screenshot path
- "copy is clear" → exact strings in the PRD, checked by the agent; tone review human
- "intuitive" → step count and discoverability checked by the agent; usability test human

Keep human checkpoints few and list them under Human checkpoints in the Delivery
contract. They sit outside the loop's Done: the loop finishes the agent criteria, then a
person reviews these together, instead of the loop stalling midway or never ending.

## Three horizons: done is not success

Every check in a PRD belongs to exactly one horizon. Put it in the wrong one and the loop
either never stops or stops too early.

| Horizon | Examples | Who verifies | Lives in |
|---|---|---|---|
| **Build** | tests, browser checks, accessibility scan, contract checks | the agent loop | Acceptance criteria — the loop's Done |
| **Release** | canary error rate, performance budget in staging, phase exit numbers | the deploy pipeline or a person | Rollout and rollback |
| **Outcome** | adoption, retention, task success after N days | analytics, weeks later | Success metrics |

The loop stops on the build horizon only. A success metric is never an acceptance
criterion. Likewise, a requirement that can only be measured in production — a
latency guardrail read from APM, a canary error rate — is not an NFR: it is a guardrail
metric in Success metrics or an exit criterion in Rollout. Don't invent a local proxy
for it unless the proxy really measures the same thing. What *is* a criterion: the instrumentation that will measure it — "When an
export completes, the system shall emit `export_completed` with `row_count` and
`format`."

Acceptance criteria are per feature. Project-wide quality — tests pass, lint clean,
typecheck — is the project's definition of done; the Delivery contract names those
commands instead of restating them as criteria.

## What counts as proof

- A check counts only if it exercises real behaviour and an assertion observes the
  outcome.
- Does not count: grep or text-search matches, snapshot-only tests, "did not throw"
  tests, tests that mock the thing under test, a log line saying it worked.
- Never delete, skip or weaken an existing test to make a criterion pass.
- The implementer does not certify alone: the Verify step is re-run from a clean state,
  ideally by a separate verifier.

## Judgement checks the script can't do

Before presenting the PRD, read the criteria once more against these:

- Each criterion checks one behaviour, and its Then is observable from outside.
- Each Given is reproducible — the data exists or the Verification environment says how
  to create it.
- No criterion prescribes implementation (table names, libraries) unless it is a real
  constraint stated in the PRD. The test: would this wording have to change if the
  implementation did?
- Any criterion whose Then contains "and" across different outcomes is two criteria —
  unless it is a declared flow test, whose Then lists each step's observable outcome.
- No two requirements contradict; no story crosses a non-goal.
- Numbers in criteria match the numbers in requirements and NFRs.
- Every default the user didn't confirm is an `[ASSUMED]` entry, not a silent fact.
- Every factual claim anywhere in the PRD — persona details, evidence, workaround, why
  now, glossary — came from the user or from recon, or is tagged `[ASSUMED]`. Unknown
  details are left out, not filled in. First drafts invent most in exactly these
  sections, and no checker sees it.
