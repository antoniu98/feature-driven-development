#!/usr/bin/env bash
# Task:     <0NNN-feature-slug> / <NN-task-slug>
# Checks:   <what this one script proves — one case only: happy path, an error path,
#           or an edge case. Split additional cases into sibling scripts.>
# Expected: <the observable outcome that means PASS>
# Run:      ./<NN>-<check-slug>.sh          (from this folder)
#
# Hand-authored by continue_task while it manually exercised this behavior. Not a
# projection — never regenerated. Re-run it any time you want to see the behavior
# for yourself.

set -euo pipefail

# --- Inputs the script cannot obtain on its own -------------------------------
# Fail fast with instructions instead of guessing. Delete if not needed.
: "${BASE_URL:=http://localhost:8080}"
# TOKEN="${TOKEN:?Set TOKEN — get one via <how to obtain it>}"

# --- Act ----------------------------------------------------------------------
echo "== <what is being exercised> =="
actual="$(
  curl -sS -o /dev/null -w '%{http_code}' \
    -X POST "$BASE_URL/<path>" \
    -H 'content-type: application/json' \
    -d '{"<field>":"<value>"}'
)"

# --- Assert -------------------------------------------------------------------
expected="200"
echo "expected: $expected"
echo "actual:   $actual"

if [[ "$actual" != "$expected" ]]; then
  echo "FAIL: <one line on what this means>" >&2
  exit 1
fi

echo "PASS"
