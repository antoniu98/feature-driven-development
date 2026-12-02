---
name: to-engineering
manual_only: true
disable-model-invocation: true
description: "MANUAL INVOCATION ONLY. Do not load or use this skill unless the user explicitly types the slash command /to-engineering or names this skill by name. Never trigger it automatically from a request to build or plan something. When explicitly invoked, it defines a feature technically from its approved PRD and Design: asks manual or auto mode, writes Engineering.md and tasks, and in auto mode builds the whole feature with every decision logged."
argument-hint: "[<0NNN-slug>] [--auto | --manual] [--update]"
---

# `to-engineering` — Feature-Driven-Design plugin entry point

The full contract for this command lives in the plugin:

- Plugin root: `${CLAUDE_SKILL_DIR}/../..`
- Contract: `${CLAUDE_SKILL_DIR}/../../.agent/commands/to-engineering.md`
- User arguments (may be empty): $ARGUMENTS

Read the contract in full, then execute it with the user's arguments. `<plugin root>` in
the contract, and in every file it points to, means the plugin root above. Every other
path (`AGENTS.md`, `docs/...`, `.agent/...`) means the target repo — the current working
directory unless `--target` says otherwise.
