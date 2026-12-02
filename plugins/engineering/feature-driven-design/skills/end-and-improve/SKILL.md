---
name: end-and-improve
manual_only: true
disable-model-invocation: true
argument-hint: "[<focus words>]"
description: "MANUAL INVOCATION ONLY. Do not load or use this skill unless the user explicitly types the slash command /end-and-improve or names this skill by name. Never trigger it automatically from a goodbye, a wrap-up, or the end of a task. When explicitly invoked before ending a session, it analyzes the chat for what went wrong, repeated corrections, friction, missed steps and wasted effort, then proposes ranked, evidence-backed improvements to skills, CLAUDE.md/AGENTS.md, memory, FDD templates or the FDD preferences config. It only proposes and never edits anything until the user picks."
---

# `end-and-improve`

Self-review of the current session. Turns this session's friction into concrete edits
that make the next session better. **Propose only.**

**Invocation:** on demand only, via `/end-and-improve`. If you are reading this without
the user having explicitly asked for it, stop and handle their request normally.

User arguments (may be empty, narrow the focus): $ARGUMENTS

## 1. Collect signals

Read this conversation only. Do not browse the repo for signals. Note each of:

- user corrections, or an instruction repeated twice or more
- rework: a change redone, a retry, a wrong first guess
- steps the user had to ask for that a skill, `CLAUDE.md` or `AGENTS.md` should have implied
- steps the agent skipped or got out of order
- wasted effort: wrong files read, long detours, avoidable questions
- context the agent lacked at the start and had to be told

Keep a signal only if you can quote or point to the turn it came from. No evidence, no idea.

## 2. Map each signal to a target

| Signal is about | Target |
|---|---|
| a skill or command misbehaving | that skill's `SKILL.md` or reference (in the plugin or repo) |
| how the user wants agents to work | `CLAUDE.md` / `AGENTS.md` (user or repo level) |
| a fact or preference worth keeping across sessions | a memory entry |
| FDD structure, templates, gates | the template or `.agent/` file concerned |
| a preference the FDD preferences config covers | that config file, only if it exists in the repo |
| something that could be checked automatically | a new check, hook or script |

Read the target file before proposing, so the edit is exact. Repo knowledge-doc ideas
(`docs/business.md`, `docs/architecture.md`, `docs/glossary.md`, `docs/capabilities/`)
may instead go through `${CLAUDE_SKILL_DIR}/../../.agent/skills/self-improve.md`.
Do not depend on any config file existing.

## 3. Filter

Drop one-offs, taste calls the user did not repeat, and anything an existing rule already
says. If the existing rule was ignored, that is a finding about enforcement, not a new rule.
If nothing survives, say so in one line. Do not pad.

## 4. Output

A ranked list, most valuable first, at most 7. Each idea:

```
N. <title>  [impact: high|med|low · confidence: high|med|low]
   Evidence: <quote or turn reference>
   Target:   <exact file path> › <section>
   Edit:     add|update|remove — <the exact text or a precise diff>
```

End with: `Apply which? (numbers, or none)`. Then stop.

## 5. Apply

Only after the user names numbers. Apply just those, one at a time. Never commit, push,
or touch other files. Memory entries are written only for the numbers picked.
