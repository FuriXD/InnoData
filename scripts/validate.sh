#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

HARBOR_BIN="${HARBOR_BIN:-$(command -v harbor || true)}"
if [[ ! -x "$HARBOR_BIN" ]]; then
  echo "Harbor not found at $HARBOR_BIN. Install Harbor 0.25.x as shown in README.md." >&2
  exit 2
fi

VERSION="$("$HARBOR_BIN" --version)"
if [[ ! "$VERSION" =~ ^0\.25\.[0-9]+$ ]]; then
  echo "Expected Harbor 0.25.x, found $VERSION" >&2
  exit 2
fi

RUN_ID="$(date -u +%Y%m%dT%H%M%SZ)"
RUN_ROOT="$ROOT/runs/$RUN_ID"
mkdir -p "$RUN_ROOT"

echo "Harbor $VERSION"
echo "Run directory: ${RUN_ROOT#$ROOT/}"

LINT_JSON="$("$HARBOR_BIN" lint tasks/click-task-01 --json)"
printf '%s\n' "$LINT_JSON" > "$RUN_ROOT/lint.json"
if [[ "$LINT_JSON" != "[]" ]]; then
  echo "Harbor lint reported findings:" >&2
  printf '%s\n' "$LINT_JSON" >&2
  exit 1
fi
echo "Lint: clean"

run_and_check() {
  local name="$1"
  local agent="$2"
  local task="$3"
  local expected="$4"
  local output="$RUN_ROOT/$name"
  mkdir -p "$output"

  "$HARBOR_BIN" run -p "$task" -a "$agent" -k 1 -o "$output" --no-delete -y

  local reward_file
  reward_file="$(find "$output" -type f -path '*/verifier/reward.txt' -print -quit)"
  if [[ -z "$reward_file" ]]; then
    echo "$name: Harbor did not write verifier/reward.txt" >&2
    exit 1
  fi

  local actual
  actual="$(tr -d '\r\n' < "$reward_file")"
  echo "$name reward: $actual"
  if [[ "$actual" != "$expected" ]]; then
    echo "$name expected reward $expected, got $actual" >&2
    exit 1
  fi
}

run_and_check nop nop tasks/click-task-01 0
run_and_check oracle oracle tasks/click-task-01 1
run_and_check mutant oracle tasks/click-task-01-mutant 0

echo "All validation gates passed."
