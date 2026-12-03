#!/bin/sh
# SessionStart: in a Feature-Driven-Design repo, tell the session where the process files
# live (this plugin version's folder) and whether the repo's data matches this version.
# Prints nothing outside such a repo. Never writes anything.
root=$(git rev-parse --show-toplevel 2>/dev/null) || exit 0
agent="$root/.agent"
[ -f "$agent/fddd.yml" ] || [ -f "$agent/SPEC.md" ] || exit 0
[ -d "$agent/templates" ] && [ -f "$root/.claude-plugin/plugin.json" ] && exit 0 # the template repo itself
plugin="${CLAUDE_PLUGIN_ROOT:?}"
spec=$(sed -n 's/^spec_version: *//p' "$plugin/.agent/SPEC.md" | head -n 1)
min=$(sed -n 's/^min_data_version: *//p' "$plugin/.agent/SPEC.md" | head -n 1)
echo "fddd $spec: this repo uses Feature-Driven-Design. Its process files (spec, command contracts, process skills, feature templates) live in this plugin, not in the repo: <plugin root> is $plugin. A link in AGENTS.md to .agent/SPEC.md, .agent/Agent.md, .agent/commands/, .agent/skills/{config,auto-mode,research,park-issue,self-improve}.md, .agent/skills/task-validation/ or .agent/features/templates/ means the same path under $plugin/.agent/. Everything else under .agent/ is this repo's data."
if [ ! -f "$agent/fddd.yml" ]; then
  echo "This repo was onboarded before fddd 26 and still holds old copies of the process in .agent/. Do not follow them. The fddd commands stop until /onboard_repo migrates the repo; tell the user."
  exit 0
fi
data=$(tr -d '\r' < "$agent/fddd.yml" | sed -n 's/^data_version:[[:space:]]*"\{0,1\}\([0-9][0-9]*\)"\{0,1\}[[:space:]]*\(#.*\)\{0,1\}$/\1/p' | head -n 1)
case "$data" in
  ''|*[!0-9]*) echo "Unreadable data_version in .agent/fddd.yml; the fddd commands will stop. Tell the user to re-run /onboard_repo." ;;
  *)
    if [ "$data" -lt "$min" ]; then
      echo "This repo's data is at fddd $data; this plugin needs $min or later. The fddd commands stop until /onboard_repo migrates it; tell the user."
    elif [ "$data" -gt "$spec" ]; then
      echo "This repo was migrated by a newer fddd ($data) than this plugin ($spec). The fddd commands stop; tell the user to update the plugin and restart the session."
    fi ;;
esac
exit 0
