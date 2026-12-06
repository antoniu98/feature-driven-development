# feature-driven-development

Feature-Driven-Design (FDD) for Claude Code: one flow per feature, from a rough idea to a
validated change. Two plugins, independently installable and independently versioned, under
`plugins/engineering/`.

---

## Installing

Add the marketplace once:

```bash
# from GitHub — owner/repo, matching the git remote
/plugin marketplace add antoniu98/feature-driven-development

# or from a local clone
/plugin marketplace add ./
```

Then install:

```bash
/plugin install fddd@feature-driven-dev-marketplace
/plugin install fdd-progress@feature-driven-dev-marketplace   # optional progress pane
```

Useful commands:

```bash
/plugin marketplace update feature-driven-dev-marketplace   # refresh the catalog
/plugin update fddd                                         # update one plugin
claude plugin list                                          # what's installed
claude plugin details fddd@feature-driven-dev-marketplace   # components + token cost
```

Marketplaces auto-refresh daily, so a version bump reaches installers without them doing anything.

### Available plugins

| Plugin | Version | What it does |
| --- | --- | --- |
| `fddd` | 29.0.0 | Feature-Driven-Design: one flow per feature. `/to-feature` (the whole flow from one rough idea, manual or auto), `/to-product-enforcement` (PRD), `/to-design` (design + HTML mockups, uses the bundled design skill), `/to-engineering` (Engineering.md + JSON tasks), `/continue_task` (build with runtime evidence, or the whole feature in auto mode), `/to-validate` (black-box scenarios and verdict), `/onboard_repo`. See below. |
| `fdd-progress` | 0.1.7 | Mod for `fddd` runs. A pane with collapsible stages synced from the feature folder, tasks grouped In progress / Blocked / To do / Done, an on-demand Haiku summary per stage, a Tracking picker (worktrees included), and a progress button above the prompt. `/fdd-progress [path]` opens it. |

---

## Publishing a new version

1. Change the plugin under `plugins/engineering/<name>/`.
2. Bump `version` in **both** `plugins/engineering/<name>/.claude-plugin/plugin.json` and the matching entry in `.claude-plugin/marketplace.json`.
3. Validate, then commit and push:

```bash
claude plugin validate plugins/engineering/<name>   # plugin manifest
claude plugin validate .                            # marketplace manifest
```

Versions are **pinned** — installers only receive an update when the version string changes.

While iterating locally, `/plugin update` is a no-op at an unchanged version. Force a refresh with:

```bash
claude plugin uninstall <name> --yes && claude plugin install <name>@feature-driven-dev-marketplace --yes
```

## fddd

`plugins/engineering/feature-driven-design/` is the `fddd` plugin and the whole
Feature-Driven-Design template repo — the plugin root is the template root. Everything a
feature goes through shows as `/fddd:<name>`:

- `skills/to-product-enforcement/` — the PRD interview, a real skill with its own files.
- `skills/product-design/` — the design knowledge (principles, foundations, components,
  states, accessibility, audit, layout check) that `/to-design` reads.
- `skills/to-design/` — the design step; it reads the bundled `product-design` skill.
- `skills/to-engineering/` — thin wrapper over `.agent/commands/to-engineering.md`.
- `commands/continue_task.md`, `onboard_repo.md` — thin wrappers over `.agent/commands/`:
  edit those, never the wrappers.

The agent-facing skills in `.agent/skills/` are not plugin skills. Its version is
`<spec_version>.0.0`, so a spec release bumps `.agent/SPEC.md`, its `plugin.json` and its
entry above together — follow its `CHANGELOG/Agent.md`, not step 1 here.

The process files live only in the plugin: onboarded repos hold their own data and a
`data_version` stamp, and run `onboard_repo` again only for a release marked **Repo
migration: required**.

---

## Plugin rules

- `.claude-plugin/` holds **only** `plugin.json`. `skills/`, `commands/`, `hooks/`, `agents/` go at the plugin root.
- Plugin names are **kebab-case** — lowercase letters, digits, hyphens.
- **A plugin must be self-contained.** No symlinks, no `../../` paths reaching outside the plugin. Those resolve in this repo but not after install, where the plugin is copied into a cache.

---

## Uninstall

```bash
/plugin uninstall <plugin>@feature-driven-dev-marketplace
```
