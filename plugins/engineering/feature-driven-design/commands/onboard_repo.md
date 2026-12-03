---
description: "The one onboarding command: set a git repo up for Feature-Driven-Design (or migrate one onboarded by an older release, removing its old process copies) and, on an existing codebase, fill its knowledge files (AGENTS.md, docs/business.md, docs/architecture.md, docs/glossary.md) in the same run; --refresh proposes updates to files that already have content."
argument-hint: "[--target=<repo>] [--no-enrich] [--refresh]"
allowed-tools: Read, Glob, Grep, Write, Edit, Bash(cat:*), Bash(mkdir:*), Bash(cmp:*), Bash(diff:*), Bash(ls:*), Bash(git ls-files:*)
---

# `onboard_repo` — Feature-Driven-Design plugin entry point

The full contract for this command lives in the plugin:

- Plugin root: `${CLAUDE_PLUGIN_ROOT}`
- Contract: `${CLAUDE_PLUGIN_ROOT}/.agent/commands/onboard_repo.md`
- User arguments (may be empty): $ARGUMENTS

Read the contract in full, then execute it with the user's arguments. `<plugin root>` in
the contract, and in every file it points to, means the plugin root above. Every other
path (`AGENTS.md`, `docs/...`, `.agent/...`) means the target repo — the current working
directory unless `--target` says otherwise.
