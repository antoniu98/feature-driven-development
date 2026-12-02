---
name: fdd-config
manual_only: true
disable-model-invocation: true
argument-hint: "[show | web]"
allowed-tools: Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/fdd_config.py *)
description: "MANUAL INVOCATION ONLY. Do not load or use this skill unless the user explicitly types the slash command /fdd-config or names this skill by name. Never trigger it automatically. When explicitly invoked, it shows the Feature-Driven-Design preferences in .agent/config.yml and lets the user edit them from the terminal or from a small web page in Claude desktop, with Save, Back to Defaults and Reset. Edits stay in a draft and change nothing until Save."
---

# `fdd-config`

Show and edit `.agent/config.yml` of the target repo (the current working directory).
Every edit goes to a draft, `.agent/config.draft.yml`, which no FDD command reads. Only
**Save** writes `.agent/config.yml`, and from then on every command obeys it.

**Invocation:** on demand only, via `/fdd-config`. If you are reading this without the
user having asked for it, stop and handle their request normally.

User arguments (may be empty): $ARGUMENTS

`CLI` below means `python3 ${CLAUDE_SKILL_DIR}/scripts/fdd_config.py`, run from the repo.
The repo must have `.agent/` (`/onboard_repo`). The keys and their meaning are in
`${CLAUDE_SKILL_DIR}/../../.agent/skills/config.md`.

## The three actions

| Action | What it does | CLI |
|---|---|---|
| **Save** | draft becomes `.agent/config.yml`; the draft is deleted | `CLI save` |
| **Back to Defaults** | every key of the draft is set to the shipped default; still unsaved | `CLI defaults` |
| **Reset** | the draft is thrown away; the saved file shows again | `CLI reset` |

## Terminal

1. Run `CLI show`. Print its table: saved value, draft value, default; a `*` marks a
   key whose draft differs from the saved value. If a draft is left from an earlier run,
   say so and offer Reset first.
2. Ask what to change, in one line. For each answer run `CLI set <key> <value>`. It
   refuses a value outside the key's list; pass its message on and ask again.
3. Run `CLI show` again and ask which action to take: **Save**, **Back to Defaults**,
   **Reset**, or **Leave the draft** (nothing is applied; the draft stays on disk). Run the
   chosen one. After Save, say the new values are in effect for the next operation.

Never run `save` without the user choosing Save in this run.

## Claude desktop (or any browser)

1. Start the page in the background: `CLI serve` (`--port N` if 8765 is taken). It binds
   to 127.0.0.1 only and prints the URL.
2. Open that URL in the built-in browser pane (`preview_start` with `url`), or give the
   user the link.
3. The page shows the saved values and lets them edit. Buttons: **Save** (writes the file,
   only enabled with changes), **Back to Defaults** and **Reset**, which change only the
   page's draft. A banner says the changes are not in effect until Save.
4. Stop the server when the user is done.

The page's draft lives in the page, not in `.agent/config.draft.yml`; Save from the page
deletes a draft file left by the terminal flow.

The user can also run the server in their own terminal. Do not edit `.agent/config.yml`
by hand-writing it from here: go through `CLI` so values are checked against the allowed
lists.
