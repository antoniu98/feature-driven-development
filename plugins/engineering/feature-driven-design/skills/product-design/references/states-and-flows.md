# States and flows

Where premium lives. AI tools design the happy path and skip status, undo and recovery
`[L2]`; your tidy demo data hides every ugly state a new user will see first `[L1]`.

## The states matrix

For every screen and every data-bearing component, design each row that applies. Missing
rows are audit findings.

| State | What the user must see | Source |
|---|---|---|
| **First use / empty** | What will appear here and the one action that fills it. An empty screen is an invitation to act | `[L1][FD]` |
| **No results** | Why (filters, search term) and how to widen | `[J]` |
| **Cleared / all done** | Confirmation it's empty because they finished | `[J]` |
| **Loading** | Something immediately: skeleton for fetches, progress for > ~1 s with known duration | `[L1]` |
| **Partial / stale** | Which parts loaded, which are out of date and when it refreshes | `[J]` |
| **Error** | What went wrong, in plain words, what to do next, and a way to do it right there | `[L2][FD]` |
| **Offline** | That it's the connection, what still works, what happens to their work | `[L2][J]` |
| **Permission / plan limit** | Why it's blocked and the exact path to unblock (e.g. "2 of 2 sessions used · refreshes 1 Nov") | `[L2]` |
| **Success / completion** | Evidence it worked (tick, toast with the same verb, item in the list) | `[L1][FD]` |
| **Ugly data** | Long strings truncated by rule, huge and zero numbers, missing images, many items, one item | `[L1]` |
| **Destructive pending** | Confirmation sized to the damage, then undo | `[L1]` |

Test it the way `[L2]` prescribes: break it on purpose. Turn off Wi-Fi mid-flow, fail a
payment, empty every list, then design those states as carefully as success screens.

## The three questions in every flow

At every step the user knows `[L2]`:

1. **What just happened?**
2. **Can I take it back?**
3. **What do I do next?**

A recording rejected as "too short" with nothing to show for it fails all three; users
"expected anything instead of nothing" `[L2]`.

## Onboarding

The minutes after sign-up are when users are least patient and most critical `[L1]`.

- **No forced tour.** Tutorials feel like a lecture and get clicked through unread `[L1]`.
- **Progressive onboarding**: one obvious action that gets a real job done, then reveal the
  next when it's finished `[L1]`.
- **Make the first step impossible to miss**: the one emphasised card, "Start here" `[L1]`
  (this is the screen's emphasis budget — `principles.md` §4).
- **Show the finish line**: a progress bar `[L1]`.
- **Celebrate the user doing the job**: confetti, a short "well done, now connect the next
  one" message or email `[L1]`.
- Empty states during onboarding are onboarding: each one teaches its action `[J]`.

## Perceived speed

Users don't need speed; they need evidence that something is happening. Two seconds is fine;
two seconds at a blank screen is not `[L1]`. (`[L1]` cites a 7 % conversion loss per second
of delay, uncited.)

| Pattern | Use when | Example |
|---|---|---|
| Skeleton screen | default for any data fetch | LinkedIn's grey bars `[L1]` |
| Progress indicator | anything over ~1 s where duration is known | `[L1]` |
| Playful animation | genuinely long jobs, long enough to feel broken | PostHog's hedgehog `[L1]` |
| Optimistic update | low-risk actions that almost always succeed; roll back visibly on failure | `[J]` |
| Platform-native spinner | on iOS, users may attribute the wait to the system rather than your app | `[L1]` |

Show a skeleton immediately, but avoid flashing it for fast responses (delay ~150–300 ms
before showing any loader) `[J]`.

## Errors and recovery

The moment premium stops being an opinion `[L2]`.

- **Service recovery paradox**: handled well, a failure can leave users as happy as no
  failure, or happier (as reported in `[L2]`). The research generally reports it as
  conditional on the failure not being severe or repeated `[J]`, so recovery never excuses
  the failure.
- **Never leave them alone in the scary moment.** A declined payment gets a message telling
  them what to check (their balance) and a contact-support button right there `[L2]`.
- **Turn failure into something good where you can**: Chrome's offline T-Rex turned a dead
  page into a game `[L2]`.
- Error copy: what happened, why if known, what to do, and the action to do it. In the
  interface's voice, no apology, never vague, never a raw code alone `[FD][J]`.
- Keep the user's work: failed submits keep their input; failed uploads can retry `[J]`.
- Inline errors for fields, banners for page-level problems, toasts only for transient
  non-blocking news `[J]`.

## Destructive, expensive and final actions

Ethical friction and the Zeigarnik effect are one insight on either side of the action
`[L1]`. Instant delete causes two harms: no way to undo, and no certainty it worked, so
users refresh to check `[L1]`.

- **Confirm proportionally.** Destructive, expensive or final → confirmation. It isn't
  friction, it's certainty `[L1]`.
- **Truly serious → type the name** (Supabase: type the database name to delete it). It's
  made to be tedious because it's the danger zone `[L1]`.
- **The warning names the object, states exactly what is lost, and says it can't be undone**:
  "Delete the Q3 launch plan. This removes the project and all of its tasks. This can't be
  undone." `[L1]`
- **Then show the result and still offer undo**: "Project deleted" with 5 s to undo `[L1]`.
  Prefer soft delete + undo over a confirm dialog for frequent, recoverable actions `[J]`.
- Never confirm routine, reversible actions; confirmation fatigue trains users to click
  through `[J]`.

## Completion

Unfinished-feeling actions nag at people (Zeigarnik) `[L1]`. Every action ends with
evidence: spinner then tick, a toast, the item visibly changed `[L1]`. Celebration
(confetti) is for milestones, not every save `[L1][J]`.

## Value shown

- **Value tracker**: "Your impact this month: saved 30 hours, automated 100 tasks, found 26
  leads" `[L1]`. Nobody assumes they're getting lots of value; unshown, they assume nothing
  `[L1]`.
- Milestone moments ("you've posted 25 times and saved 10 hours", plus confetti) `[L1]`.
- Only real, defensible numbers; a fabricated "hours saved" destroys the trust it's meant
  to build `[J]`.

## Beyond fixing: making the task easier

Fixing mistakes cleans the screen; product design makes the whole task easier `[L3]`:

- Keep the main action reachable wherever the user decides (sticky action area) `[L3]`.
- Keep context while scrolling (title into sticky nav; content card sliding over the image)
  `[L3]`.
- Remove repeated taps with presets for the common case `[L3]`.
- Ask of every flow: which step can be removed, defaulted, or remembered? `[J]`
