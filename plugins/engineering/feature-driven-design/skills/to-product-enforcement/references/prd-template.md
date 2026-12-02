# PRD template

Copy the contents of the fenced block below — not the fence lines themselves — into
the PRD file, so the frontmatter is the first line of the file. Replace every `{{…}}`
and delete every `<!-- guide: … -->` comment — `scripts/check_prd.py` fails on leftovers
of either.

Rules that keep the document machine-checkable:

- A **bold ID at the start of a bullet** (`- **FR-3** …`) is a definition. Define each ID
  once; mention it elsewhere without bold.
- IDs are never renumbered after the user has seen them. A removed requirement keeps its
  number, struck through with the bold inside — `- ~~**FR-3** …~~ removed: <reason>` — so
  references don't silently shift and the checker stops treating it as live. Remove its
  criteria the same way.
- A line saying a category does not apply carries no ID (`- Accessibility: not
  applicable — CLI only`); only real requirements get IDs, and every ID needs a criterion.
- Keep every section heading, even when short. A section that doesn't apply says
  `Not applicable — <reason>` — a reader can tell "considered and excluded" from "forgot".
- Same word for the same thing everywhere. A new synonym is a new concept to an agent.

In a Feature-Driven-Design repo (`.agent/features/` exists), the file is `PRD.md` in the
feature folder, and:

- The frontmatter also carries:
  - `feature_id` — the folder number, quoted: `"0004"`.
  - `touches` — capability names from `docs/business.md`: `[payments, new:refunds]`.
    `new:` marks a capability not listed there yet.
  - `design` — `required` whenever the feature changes any UI, otherwise `none`.
  - `size` — `small` only when all of these hold: at most 3 Must stories; no new stored
    entity, field or migration; no new role, permission rule or sign-in path; no new
    external service or dependency; at most 2 capabilities in `touches`. Otherwise
    `standard`, and `standard` when unsure. A missing `size` reads as `standard`.
  - `approved_at` — left empty until the user approves.
- A `small` PRD stays short, at most about 150 lines and 12 criteria. Sections 2, 4, 9, 10
  and 11 are one line each, or `Not applicable — small feature`; the headings stay. Every
  requirement still gets its criterion, and must-not-change behaviour still gets its own.
- Delete `### Suggested loop` and the `/cancel-ralph` sentence; `continue_task` builds it.
- Leave root files alone. New terms go in section 14; the feature's last task moves them,
  `new:` capabilities and the business rules that outlive the feature into
  `docs/glossary.md`, `docs/business.md` and `docs/capabilities/`.

---

```markdown
---
feature: {{Feature name}}
slug: {{kebab-case-slug}}
status: draft  # draft -> approved; only a human flips this
stakes: {{hobby | internal | launch}}
owner: {{person who answers open questions}}
created: {{YYYY-MM-DD}}
updated: {{YYYY-MM-DD}}
---

# PRD — {{Feature name}}

## 1. Summary

<!-- guide: 3-5 sentences that stand alone: who has what problem, what changes for them,
why now, how we will know it worked. No implementation detail. -->

## 2. Problem

### Problem statement

<!-- guide: In the user's terms, not as the absence of our solution.
Good: "Team admins can't tell who still has access after someone leaves."
Bad: "We don't have an access report." -->

### Evidence

<!-- guide: Data, tickets, quotes, observed behaviour — each with its source. If there is
none, say so and point at the assumption (A-n) that the problem is real. -->

### Current workaround

### Why now

## 3. Goals and non-goals

### Goals

<!-- guide: 1-3 outcomes, not outputs. Each maps to a success metric in section 9. -->

### Non-goals

<!-- guide: What this deliberately will not do, each with a one-line reason. Agents treat
these as hard boundaries: work outside them is scope creep, not initiative. -->

## 4. Personas

<!-- guide: Situation over demographics. Fill only what the user said or recon found; leave
unknown details out rather than inventing them. A persona not backed by research is a
proto-persona: keep it, and add an [ASSUMED] entry in section 10. -->

| Persona | Who they are | Situation and job | Today | Access | Primary |
|---|---|---|---|---|---|
| {{name}} | {{role, skill level, device, frequency}} | When {{situation}}, I want to {{motivation}}, so I can {{outcome}} | {{current workaround and what it costs them}} | {{role / permissions}} | yes |

**Not for:** {{users this deliberately does not serve, and why}}

## 5. User stories

<!-- guide: One line each, MoSCoW priority. Each story is independently demoable and is
covered by at least one AC. Must = without it the feature does not solve the problem. -->

- **US-1** · Must · As a {{persona}}, I want {{capability}}, so that {{outcome}}.

## 6. Behaviour

### Main flow

<!-- guide: Numbered steps from the persona's entry point to the outcome. Add a mermaid
flowchart when the flow branches. -->

### Alternative and error flows

### States

<!-- guide: What the user sees when empty, loading, partially loaded, failed, forbidden,
offline — whichever apply. -->

### Functional requirements

<!-- guide: EARS, one "shall" per line (see references/acceptance-criteria.md).
  The <system> shall <response>.
  When <trigger>, the <system> shall <response>.
  While <state>, the <system> shall <response>.
  If <unwanted condition>, then the <system> shall <response>.
  Where <feature or configuration>, the <system> shall <response>. -->

- **FR-1** When {{trigger}}, the {{system}} shall {{response}}.

### Must not change

<!-- guide: Existing behaviour a plausible implementation could break, named as behaviour,
not files. Written as FRs so each gets a regression AC. -->

- **FR-2** The {{system}} shall continue to {{existing behaviour}}.

### Business rules and data

<!-- guide: Limits, enums with their default, validation rules, what is created / updated /
deleted, retention, ownership. Exact values only. -->

## 7. Non-functional requirements and constraints

<!-- guide: Only those that matter here, each with a number or a named standard; latency as
percentiles. Build-time measurable only - production-only numbers are guardrail metrics in
section 9. For an expected category that does not apply, one line without an ID:
"- Accessibility: not applicable - CLI only". Genuine technical mandates go here as
"Constraint: ...". -->

- **NFR-1** {{Category}}: {{measurable requirement}}.

## 8. Acceptance criteria

<!-- guide: The loop's stop condition. One behaviour per criterion; failure paths and
must-not-change cases get their own criteria. Format: references/acceptance-criteria.md. -->

#### AC-1 — {{short name}}

- **Covers:** US-1, FR-1
- **Given:** {{precondition, with concrete data}}
- **When:** {{single action or event}}
- **Then:** {{observable outcome}}
- **Verify (test):** {{how the check is performed}}
- **Expected:** {{the exact observation that means pass}}
- **Verified by:** agent

#### AC-2 — {{existing behaviour}} is unchanged

- **Covers:** FR-2
- **Rule:** {{the existing behaviour, stated as it holds today}}
- **Verify (test):** {{existing tests that cover it, or a characterization test written first}}
- **Expected:** {{named tests}} pass unmodified, before and after the change
- **Verified by:** agent

#### AC-3 — {{non-functional requirement}} holds

- **Covers:** NFR-1
- **Given:** {{the load, data volume or environment the NFR names}}
- **When:** {{the measurement is taken}}
- **Then:** {{the measured value}}
- **Verify (command):** {{the script or tool that measures it}}
- **Expected:** {{the threshold, e.g. p95 at or under 400 ms}}
- **Verified by:** agent

## 9. Success metrics (not loop-verifiable)

<!-- guide: Outcomes measured after release. The build loop never waits on these. The
instrumentation that makes them measurable IS an acceptance criterion - cite it. -->

<!-- guide: Prefer ratios or per-user averages to raw counts; if the user chose a raw count,
keep it and note the trade-off. Every primary metric gets at least one guardrail; a
guardrail's target is how much it may worsen. Production-only requirements live here. -->

| Metric | Definition | Type | Baseline | Target | Window | Source |
|---|---|---|---|---|---|---|
| {{metric}} | {{numerator / denominator, population}} | {{primary / input / guardrail}} | {{value or "unknown - instrument first"}} | {{value, or "no worse than baseline + X"}} | {{e.g. 30 days after full rollout}} | {{event or query, AC-n}} |

## 10. Assumptions and risks

### Assumptions

<!-- guide: Beliefs about the world the PRD rests on (the problem is common, a baseline, a
persona's habits) - [ASSUMED] until evidence backs them, however readily the user agreed - plus
choices the user skipped and defaults you introduced while drafting. [CONFIRMED] - evidence now
backs it; cite the source. Choices the user made live in the requirements, evidence lives in
section 2 - don't copy either here. Defaults that change a Must story's behaviour are marked ⚑. -->

- **A-1** [ASSUMED] {{statement}} — if wrong: {{impact}} — validate by: {{how}}

### Risks

<!-- guide: Cover value, usability, feasibility and viability. Include the pre-mortem: the
top three reasons this fails six months from now. Name the riskiest assumption - important,
no evidence - and how it gets validated. -->

- **R-1** {{value | usability | feasibility | viability}} — {{risk}} — mitigation: {{action}}

## 11. Scope, appetite and rollout

### Release slices

<!-- guide: What ships first (the Musts) and what is deliberately later. -->

### Appetite

<!-- guide: How much effort this is worth, decided up front — it bounds the solution. -->

### Rabbit holes

<!-- guide: Known traps and how this PRD sidesteps them. -->

### Rollout and rollback

<!-- guide: Flag or direct; each phase with a numeric exit criterion; the rollback trigger as
a number ("error rate above 2% for 10 minutes") and the mechanism. -->

### Dependencies

## 12. Open questions

| # | Question | Blocking | Owner | Default if unanswered |
|---|---|---|---|---|
| 1 | {{question}} | {{yes / no}} | {{owner}} | {{what happens if nobody answers}} |

## 13. Delivery contract

<!-- guide: Written for the orchestrator and coding agents that implement this PRD. -->

### Verification environment

- Run the app: {{command}}
- Tests / typecheck / lint: {{commands}}
- Seed data and fixtures: {{how to get the state each Given needs}}
- Accounts: {{env var names only - never secrets}}
- Browser checks: {{base URL, how to sign in}}
- Parallel copies: {{how to start another copy of the app with its own data and port, for testers running at the same time; or "none"}}

### Done when

<!-- guide: Only what an agent can establish alone - this is the loop's stop condition. -->

1. Every criterion marked **Verified by: agent** passes its Verify step with its Expected
   observation, with evidence recorded (command output, test name, screenshot path).
2. Universal gates are green on the final state: {{test, typecheck and lint commands}}.
3. Every Must-not-change criterion is re-run on the final state, not only when written.
4. No open question marked blocking remains, and none was added during the work.

### Human checkpoints

<!-- guide: Criteria marked "Verified by: human", presented together after the loop ends, with
the evidence a person needs to judge them. The feature is accepted when these are approved. -->

- {{AC-n — what to show the reviewer, or "None"}}

### Proof rules

- A check counts only if it exercises real behaviour and an assertion observes the
  outcome. Does not count: grep or text matches, snapshot-only or no-throw-only tests,
  tests that mock the thing under test.
- Never delete, skip or weaken an existing test to make a check pass.
- The agent that implemented a criterion does not certify it alone: re-run its Verify
  step from a clean state, or have a separate verifier do it.

### Stop and escalate

- A criterion cannot be met as written, or two requirements contradict: stop that work,
  add it to section 12, do not reinterpret the PRD.
- Three distinct approaches fail on one criterion: stop it, record what was tried.
- Work depends on a blocking open question: stop that work, continue the rest.
- Every remaining criterion is blocked: write the blockers into section 12 once, then
  make no further changes. A loop keeps iterating until its cap; the user can end it
  sooner with `/cancel-ralph`.

### Suggested loop

<!-- guide: --max-iterations is the only exit when work blocks: pick a cap you would accept
burning while blocked, never unbounded. -->

/ralph-loop "Implement PRD-{{slug}}.md following its section 13 Delivery contract. Output <promise>ALL AGENT CRITERIA VERIFIED</promise> only when every Done-when item holds." --completion-promise "ALL AGENT CRITERIA VERIFIED" --max-iterations {{n}}

## 14. Glossary

| Term | Meaning | Not to be confused with |
|---|---|---|

## Appendix — Interview log

<!-- guide: One line per question, numbered as asked (1, R2-1). Accepted defaults are one
entry: "Accepted defaults D1-D21, except D16 -> ..., D19 -> ...". -->

- {{1}} Q: {{question asked}} → A: {{answer given, or "accepted recommendation: …"}}
```
