# Interview dimensions

The checklist behind every round. For each dimension: the test that says the answer is
good enough, the questions to ask when it isn't, the defaults you assume instead of
asking, and the answers to push back on.

Use it as a scan, not a script. A question is asked only when the dimension is unknown,
the answer changes the PRD, and recon couldn't settle it. Order of dimensions is roughly
the order decisions depend on each other — earlier answers reshape later questions.

---

## 1. Stakes and appetite

**Good enough when:** you know whether this is a hobby, an internal tool or a customer
launch, and how much effort it is worth before work starts.

**Ask:** Who will see this — just you, the team, or customers? How much is it worth —
an afternoon, a week, a cycle? If it ran over, would you cut scope or extend time?

**Default:** inferred from the project (personal repo → hobby; product with users →
launch). If recon makes it obvious, list it as an assumption; if not, it is the first
question of round one, because it sets the depth of everything after it.

**Push back on:** no appetite at all. Without one, scope grows to fill whatever the
agent can generate. Propose one.

## 2. Problem and evidence

**Good enough when:** the problem fits in one or two sentences with no solution nouns
(button, page, endpoint), more than one solution could address it, and you know how we
know it is real, what it costs, and why now.

The second test is Teresa Torres's: if only one solution could ever address the
"problem", it is a solution in disguise — dig one level up.

**Ask:** Tell me about the last time this happened — who, when, what did they do next?
How do you know it's real — tickets, data, a conversation, your own use? What happens if
we ship nothing? Why this quarter and not next?

Ask about past behaviour, never hypotheticals: "would people use this?" gets the answer
people think they should give.

**Default:** none for evidence — if there is none, it becomes assumption A-1 ("the
problem is real and common enough"), and the riskiest-assumption question (dimension 12)
gets more weight.

**Push back on:** "users want X" (that is a solution — what are they trying to get
done?); "it would be nice" (for whom, and what breaks without it?); a problem nobody has
observed.

## 3. Personas

**Good enough when:** the primary persona is named with their context — role, skill,
frequency, permissions — secondary personas are listed, and the users this is **not**
for are named. Each persona traces to at least one story.

**Ask:** Who hits this most — describe one real person? Who else touches the result
(admin, reviewer, recipient)? Who must not be able to do this? Who are we deliberately
not serving?

**Default:** personas already present in the code (roles, plans, permission levels),
stated as found facts for confirmation. A persona sketched without research is a
proto-persona — fine to use, but tag it `[ASSUMED]`. Attach a situation, not
demographics: what triggers the need matters more than age or title.

**Push back on:** "all users" — different users need different defaults, permissions and
error messages. Without a named persona, "the user" stretches to fit whatever argument is
being made. Name the one this is designed for; the rest get "must not break" status.

## 4. Outcome and goals

**Good enough when:** you can finish the job story "When ⟨situation⟩, I want to
⟨motivation⟩, so I can ⟨outcome⟩" for the primary persona, and there are one to three
goals phrased as outcomes, each mapping to a metric.

**Ask:** When this works, what can they do that they couldn't before? What will they do
next with the result? What would make you call this a failure even if it shipped?

**Push back on:** outputs posing as outcomes ("ship the export page") — ask what changes
for the user when it exists.

## 5. Current state and workaround

**Good enough when:** you know what users do today instead, what the system does today
in this area (from recon), and what must stay working.

**Ask:** What do they do today instead — spreadsheet, support ticket, a script, nothing?
Is the workaround good enough for some users? (They may resist change.)

**Default:** current behaviour comes from the code, not from the user. Present it as
found.

## 6. Scope

**Good enough when:** stories are listed with MoSCoW priority, Must stories alone solve
the core problem, non-goals are explicit, and there is a first release slice.

**Ask:** What's the smallest piece that delivers value on its own? Which of these are
later? What might someone reasonably expect that we are not doing?

**Default:** propose the slice yourself; the user corrects. The test for Must: "if we cut
this, does the feature still solve the problem?" If yes, it is not a Must.

**Push back on:** everything being a Must; a scope that exceeds the appetite (list what
you'd cut); scope that is several features (propose separate PRDs).

## 7. Behaviour

**Good enough when:** for each Must story you can write the main flow, the error flows,
the states the user sees, the business rules with exact values, and what data is
created, changed or deleted.

**Ask, per story where unclear:** What triggers it? What exactly does the user see on
success? On each failure? When there is nothing yet? What are the limits (size, count,
length, rate) and what happens at the limit? What if it is done twice? By two people at
once? Is anything deleted, and can it be undone?

**Default:** platform conventions for loading, empty and generic error states; existing
patterns in the codebase for similar flows. List them as assumptions.

**Push back on:** "show an error" (which message, where, what can they do next?);
"handle edge cases" (name them); "like X does" (which specific behaviour of X?).

## 8. Must not change

**Good enough when:** the existing behaviours a plausible implementation could break are
named, as behaviour rather than files, and each will get a regression criterion.

**Ask:** What would you be most upset to see broken by this? Which existing flows share
the data or screens this touches?

**Default:** from recon — flows reading the same data, shared components, public API
contracts, existing tests in the area. Offer them as a list to confirm.

## 9. Non-functional requirements

**Good enough when:** each category that matters here has a number or a named standard,
and each category a reader would expect but which doesn't apply says why.

Scan these; ask only about the ones the feature actually stresses:

| Category | Typical question |
|---|---|
| Performance | What volume (rows, files, users) must it handle, and what response time at that volume? |
| Security and authorisation | Who must be refused, and what must they never see? |
| Privacy and data | Is personal data involved — retention, deletion, export, consent? |
| Accessibility | Which standard (e.g. WCAG 2.2 AA), keyboard-only use, screen readers? |
| Internationalisation | Languages, locales, currencies, time zones, right-to-left? |
| Compatibility | Browsers, devices, OS or API versions that must keep working? |
| Reliability | What happens when a dependency is down? Retries, timeouts, idempotency? |
| Observability | Which events or logs prove it is working in production? |
| Compliance | Any regulation, audit trail or approval requirement? |
| Migration | Existing data that must be converted or backfilled? |
| Wider impact | Does it touch pricing, the public API, other markets, support docs or legal terms? |

Performance numbers are percentiles, never averages — a healthy mean hides the 1 % of
requests that take five seconds. For web pages, split by horizon: lab numbers an agent can
measure are NFRs (Lighthouse LCP ≤ 2.5 s, Total Blocking Time ≤ 200 ms, CLS ≤ 0.1 on a
named device profile); field Core Web Vitals at the 75th percentile (LCP ≤ 2.5 s,
INP ≤ 200 ms, CLS ≤ 0.1) are guardrail metrics, because only real users produce them.

Genuine technical mandates ("must use the existing auth service") are constraints, not
design: record them as NFRs prefixed `Constraint:`.

**Default:** the project's existing standards (found in recon) — stated as assumptions.

**Push back on:** "fast", "secure", "scalable", "accessible" with no number or standard.
See the rewrites in `acceptance-criteria.md`.

## 10. Success metrics

**Good enough when:** a primary metric is tied to a goal and has a definition (numerator,
denominator, population), a baseline (or "unknown — instrument first"), a target and a
window; at least one guardrail is paired with it, with how much it may worsen; and the
instrumentation needed to measure them is a requirement.

**Ask:** How will you know in a month that this was worth it? What number moves, what is
it today, and is it logged? What could the improvement hurt (support tickets, latency,
conversion elsewhere), and by how much is acceptable?

**Default:** propose a metric from the goal with Google's HEART categories (Happiness,
Engagement, Adoption, Retention, Task success) and the Goals → Signals → Metrics chain:
pick a signal that moves only when the experience gets better or worse. Use ratios or
per-user averages — raw counts grow with the user base. Mark target and baseline
`[ASSUMED]` if the user has no numbers. "Not measured" is acceptable for a hobby — with
the reason written down.

**Push back on:** vanity metrics (page views for a workflow feature); a target with no
window; a metric with no guardrail; a metric the product can't observe today, with no
plan to instrument it.

## 11. Verification environment

**Good enough when:** an agent could, unattended, start the app, reach the state every
Given needs, run the checks, and sign in for browser checks — or you know which criteria
need a human.

**Ask, only what recon can't find:** Is there seed data or a fixture for this area? Which
test accounts can an agent use (names of env vars — never the secrets)? Anything the
loop must never touch — production data, real payments, real emails?

**Default:** commands from the repo (package scripts, Makefile, CI config). Present as
found.

**Push back on:** a criterion whose Given can't be produced by anyone but a human — find
a fixture or mark the criterion human.

## 12. Assumptions and risks

**Good enough when:** every unconfirmed default is listed as an assumption with its
impact if wrong; the four product risks have been considered; and the riskiest
assumption is named with how it will be validated.

The four risks (Cagan): **value** — will they use it or choose it? **usability** — can
they figure it out? **feasibility** — can it be built with what we have? **viability** —
does it work for the business (cost, legal, support, brand)?

Rank assumptions as David Bland does: by importance × evidence. The **riskiest
assumption** is important and has no evidence behind it — it gets a validation step.

**Ask:** Which belief, if wrong, sinks this — and what evidence do we have for it? It's
six months from now and this failed: what are the top three reasons? How cheaply could
we find out before building all of it?

## 13. Rollout and dependencies

**Good enough when:** you know how it reaches users (all at once, flag, beta group), each
rollout phase has a numeric exit criterion, the rollback trigger is a number ("error rate
above 2 % for 10 minutes"), and you know what it depends on and who signs off.

**Ask:** Behind a feature flag or straight to everyone? How do we turn it off, and what
number triggers that? Does anything or anyone need to be ready first?

**Default:** the project's existing rollout practice; for hobby stakes, "ships directly,
rollback by revert".

## 14. Terminology

**Good enough when:** every domain term in the PRD has one meaning and one name.

**Ask:** only when the user and the codebase use different words for the same thing, or
one word for two things: "You say 'team', the code says 'workspace' — same thing?"

---

# Worked example — round one

The facts and numbers below are illustrative — they belong to this imaginary project.
Never carry them into a real interview; every fact there comes from that project's recon.

Idea, as given: *"let users export their transactions to CSV"*. Recon found a Remix app
with roles `owner`, `member`, `viewer`; a `/transactions` page with filters; no existing
export; tests run with `pnpm test`, e2e with Playwright against seeded data.

> **What I think you're asking for**
> Account owners need their transaction history outside the app — probably for
> accounting or tax — and today they can't get it. You want a CSV download of
> transactions, respecting the current filters, from the transactions page.
>
> **Pushback**
> "Export to CSV" is a solution. If the real job is "hand my accountant what they need",
> the format and columns matter more than the button. Question 1 checks this.
>
> **What I found**
> - Roles: owner, member, viewer (`app/models/roles.ts`). Viewers can see transactions.
> - `/transactions` supports date-range and status filters (`app/routes/transactions.tsx`).
> - No analytics events exist for this page.
> - Checks: `pnpm test`, `pnpm e2e` with seed `db/seed/transactions.ts` (1,200 rows).
>
> **Assumptions unless you object**
> ⚑ D1. Customer-facing launch, appetite about one week; if it runs over, cut scope.
> ⚑ D2. Export respects the filters currently applied on the page.
> D3. Amounts are exported as plain numbers with a separate currency column.
> D4. Dates in ISO 8601, in the account's time zone.
>
> **Questions**
>
> *Problem*
> 1. What will people mostly do with the file?
>    Why it matters: decides columns and format.
>    A) Send to an accountant / import into accounting software — **Recommended**: the
>    usual reason for transaction exports
>    B) Personal analysis in a spreadsheet
>    C) Migrate to another product
> 2. How do you know people want this — requests, tickets, your own need?
>    Why it matters: without evidence this ships on an assumption, and I'll log it as one.
>    Only you know this — no recommendation; "none" is a valid answer.
>
> *Personas and access*
> 3. Who may export?
>    Why it matters: the file leaves the app, so this is the main privacy decision.
>    A) Owners only — **Recommended**: exports leave the app, so the narrowest role first
>    B) Owners and members
>    C) Anyone who can see transactions, viewers included
>
> *Scope*
> 4. Is a CSV enough, or must it import cleanly into a specific tool?
>    Why it matters: a named tool's import format fixes columns, order and encoding.
>    A) Generic CSV — **Recommended** for the first slice
>    B) A specific tool's import format (name it)
> 5. What is the largest export we must support?
>    Why it matters: decides whether this can be a direct download or must be generated
>    in the background.
>    Recommended: 50,000 rows as a direct download; refuse above that with a message.
>
> *Success*
> 6. How will you know in a month this was worth it?
>    Why it matters: decides the success metric and the event the export must emit.
>    A) Share of active owners who export at least once — **Recommended**
>    B) Fewer support requests for statements
>    C) Not measured — it's a small convenience
>
> *Must not change*
> 7. Anything you'd hate to see broken?
>    Why it matters: each answer becomes a regression check the build loop re-runs.
>    Recommended: the transactions page's filter and pagination behaviour stay exactly
>    as they are.
>
> **How to answer:** `yes` accepts every recommendation and assumption; or e.g.
> `1B, 3: owners and members, 5: 10k is plenty, D1: internal only`. Anything you skip
> I take as recommended and mark assumed.

What this example does on purpose: the restatement comes first; facts are presented,
not asked; stakes are settled as an assumption because recon made them obvious;
low-impact choices are assumptions, not questions, with the ones that matter flagged ⚑;
every question has a reason and a recommendation; no question is a topic label
("Format?"); the problem is challenged once without lecturing.
