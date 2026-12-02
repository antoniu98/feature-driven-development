# Principles

The laws underneath every trend. Interface fashion turns over every few years
(skeuomorphic, flat, neomorphic, glass, today's white-space-and-tables); these don't `[L1]`.

## 1. Users buy a result, not an interface

People don't wander your app as tourists; they came to get a job done, and the result is
all they care about `[L1]`. You built the maze and know every corridor; they've never seen
it. That intuition can't be unlearned, so hold their hand far more than feels necessary,
and watch real sessions (session replay such as Hotjar or PostHog) instead of trusting
your own sense of what's obvious `[L1]`.

The one question for any element on any screen: **does this help the user complete the
job they came here for?** If it's decoration, delete it `[L1]`. AI decorates; your job
is to inform `[L1]`.

## 2. Start from intent, expand only when intent expands

Don't open a blank canvas and start placing cards and sidebars; that's starting at the
end. Start with what the person arrived to do `[L1]`.

- **Each page answers one question.** The teams page doesn't need analytics; that's what
  the analytics page is for. Audit: for every page, name the one thing someone comes there
  for, and remove what isn't that `[L1]`.
- **Functionality expands when intent expands, never because there was space to fill.**
  Notice a second intent in real use (someone browsing rather than searching needs
  filters), then add for it. Adding something because it might be cool puts words in the
  user's mouth `[L1]`.
- **Lists are what their name says.** A tab called Guests is a list of guests, not guest
  statistics `[L1]`.

## 3. Subtract

When there's nothing left to remove, it's done. The instinct is to see how much fits; the
right question is how little the user needs to complete the job. Before adding, try
deleting `[L1]`. Words are subject to the same rule: each written element does one job
`[FD]`.

## 4. Hierarchy: every screen is a sentence with one subject

Hierarchy tells the user where to look, through size, weight, colour and space. If
everything has the same weight, the user reads all of it to find the one thing they want
`[L1]`. Pick the element per screen that matters and turn the volume down on everything
around it `[L1]`. Spend boldness in one place and keep the rest quiet and disciplined `[FD]`.

Emphasis is a budget: one loud element per screen (the primary action, the key number, the
"start here" card). A saturated, shadowed onboarding card is fine *because* it's the only
loud thing `[J]` — see §8.

Two opposite routes reach the same end: Basecamp uses almost nothing (bold titles, muted
secondary text); Airtable makes rows scannable with colour-coded statuses. Both keep colour
on the data `[L1]`.

## 5. One product, not a pile of screens

People use the app for months as one product. Teams review it one screen at a time, each
looking great in a happy-case prototype; the daily user sees screen 80 next to screen 1
`[L2]`. Users are bad at reporting how much inconsistency slows them: in a 2009 York study,
moving a nav bar mid-task more than doubled time on page, and most participants believed it
hadn't slowed them much `[L2]` (the speaker applies this by analogy to inconsistent screens).
AI makes it worse: a new screen in a minute means 80 screens that don't quite agree `[L2]`.

- **Same action, same word, everywhere.** Delete on one screen and Remove on another is
  friction users never report; they just find the app annoying `[L1]`. The button that
  says Publish produces a toast that says Published `[FD]`.
- **Same situation, same pattern.** Undertone had two screens for running out of sessions;
  the fix was one pattern for both: a "2 out of 2 sessions used" badge, a plain line, and
  the exact refresh date `[L2]`.
- **Design for the system, not one screen.** Icons over a photo looked fine only because
  that photo was dark; on a bright one they vanished. Every element must work with every
  content it will ever hold `[L3]`. A product photo that's beautiful alone still fails if it
  makes the catalog grid inconsistent `[L3]`.
- **Write the rules down.** A one-page doc (type sizes, button heights, spacing steps, the
  action verbs) pasted into every AI session, because the AI forgets `[L1]`. Template:
  `assets/design-rules.template.md`.

## 6. Premium is evidence, not looks

The look gets a product picked; evidence of quality gets it called premium (packaging
studies, as reported in `[L2]`). AI gives everyone the same decent look, so "decent" is
the commodity ceiling `[L2]`. The evidence lives in three places `[L2]`:

1. **The parts AI leaves out**: what the system is doing, undo, recovery. In the cited
   study about a quarter of AI tools' stated design reasoning never reached the interface,
   and these were the parts skipped ("design theater") `[L2]`. In every flow the user always
   knows what just happened, that they can take it back, and what to do next `[L2]`.
2. **The product as one whole** (§5).
3. **When things go wrong**: handled well, a failure can leave users as satisfied as no
   failure, or more (service recovery paradox, as reported) `[L2]`. See
   `states-and-flows.md` § Errors.

Whatever AI tools learn, every competitor gets the same day; it becomes the new floor. The
durable edge is having thought through every state for your users `[L2]`.

## 7. Boring chrome, meaningful colour

Restraint reads as trust: grayscale, white space and little colour (Stripe, Attio) versus a
screen of glowing buttons and gradients competing for attention `[L1]`. Muted is not dull:
the product speaks for itself and the interface guides users toward their result rather
than trying to excite them `[L1]`. Colour is reserved for things that show something:
data, status, the primary action `[L1][L3]`. Details in `foundations.md` § Colour.

## 8. Where the sources disagree

| Tension | Resolution |
|---|---|
| `[L1]` muted "boring" palette vs `[FD]` "distinctive, take aesthetic risk" | Different layers. **Product chrome** (where people work daily) is restrained. **Brand moments** (landing page, onboarding hero, empty-state illustration, logo, one signature detail) carry the distinctiveness. Both sources agree on the core: boldness in one place `[J]`. A distinct typeface, a characteristic accent hue, or one signature interaction is how a restrained app avoids looking like every other restrained app `[FD][J]`. |
| `[L1]` uses an uppercase section label ("RECENT ACTIVITY") vs `[FD]` lists all-caps labels as a generated tell | Uppercase only for a real structural role (a section title in a dense UI, a small category label), with added letter spacing `[L3]`, used consistently. Never as an eyebrow above every heading `[FD]`. Default to sentence case `[J]`. |
| `[L3]` "slightly reduce body text contrast" | Only while staying at or above WCAG AA 4.5:1 `[STD]`. Soften by moving from near-black to a dark grey, never to light grey `[J]`. |
| `[L1]` approves a saturated, shadowed "start here" card and full-colour customer logos, against its own colour rule | Emphasis budget (§4): one loud element per screen is the rule working, not breaking. Logos are third-party content, not chrome `[J]`. |
| `[L1]` "no animation in the app except completion" vs `[FD]` "motion that answers a user's action is welcome" | No ambient or decorative motion in product UI. Motion that shows what changed in response to an action (open, expand, confirm, reorder) is allowed, short, and respects reduced motion `[FD][STD]`. See `foundations.md` § Motion. |
| `[L1]` "screenshot apps you like and tell the AI to copy this design" vs the thesis that AI output looks templated because it's derivative | References inform the brief (density, structure, hierarchy); they are not a target to clone. Extract the *rules* from references into `design-rules.md`, then design for this subject `[J]`. |
| `[L3]` removes the "price" label as redundant vs accessibility | Visually unlabeled is fine when meaning is obvious (currency symbol), but the value keeps an accessible name, and paired controls (quantity selector) get labels too `[L3][STD]`. |

## 9. Classic heuristics worth naming `[STD]`

Use these as a vocabulary in critique; they overlap with the sourced rules above.

- **Nielsen's 10**: visibility of system status · match with the real world · user control and freedom (undo) · consistency and standards · error prevention · recognition over recall · flexibility and efficiency · aesthetic and minimalist design · help users recognise, diagnose and recover from errors · help and documentation.
- **Fitts's law**: time to hit a target grows with distance and shrinks with size. Primary actions large and near where the eye and thumb already are; destructive actions away from them.
- **Hick's law**: decision time grows with the number of choices. Fewer options per step; preset choices for the common case (e.g. 500 g / 1 kg / 2 kg `[L3]`).
- **Gestalt proximity and common region**: spacing creates grouping. Related items closer than unrelated ones; spacing is about relationships, not more empty space `[L3]`.
- **Processing fluency**: what's easy to take in is judged more favourably. `[L2]` describes the effect ("the brain keeps score" of mental effort); the name is from the research literature.
- **Jakob's law**: users spend most of their time in other products; follow the conventions they already know unless breaking one buys something clear.
