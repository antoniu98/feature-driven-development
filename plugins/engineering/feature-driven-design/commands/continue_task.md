---
description: "Pick up the next Feature-Driven-Design task (or the one given), execute it, validate it against runtime behavior, record the evidence, and regenerate the projections."
argument-hint: "[<0NNN-slug>/<NN> | <NN> | --feature=<0NNN-slug>] [--auto | --manual]"
---

# `continue_task` — Feature-Driven-Design plugin entry point

The full contract for this command lives in the plugin:

- Plugin root: `${CLAUDE_PLUGIN_ROOT}`
- Contract: `${CLAUDE_PLUGIN_ROOT}/.agent/commands/continue_task.md`
- User arguments (may be empty): $ARGUMENTS

Read the contract in full, then execute it with the user's arguments. `<plugin root>` in
the contract, and in every file it points to, means the plugin root above. Every other
path (`AGENTS.md`, `docs/...`, `.agent/...`) means the target repo — the current working
directory unless `--target` says otherwise.
