---
status: draft           # draft → approved (the design gate)
feature_id:             # matches the folder prefix, e.g. "0003"
created_at:             # ISO date when to-design ran
approved_at:            # ISO date when the user flipped status to approved
---

# Design: <feature title>

## Design baseline

<Where the app's existing design lives (`docs/design-rules.md` when it exists), and what
this feature follows from it. If none existed, link the feature's `design-rules.md`.>

## New patterns

- <Anything the existing design didn't cover, and why it was needed. Or "None".>

## Flows

<One flow per Must story: the path through the screens, including failure paths.>

## Screens

### <Screen name> — [`mockups/NN-<screen>.html`](mockups/NN-<screen>.html)

- **Job:** <the one question it answers or the one job it completes>
- **Covers:** <US, FR and AC ids>
- **States:** <default, empty, loading, error, success, others that apply>
- **Copy:** <labels, errors and empty-state text that matter>

## Decisions to check

- <Choices the user should look at before approving.>
