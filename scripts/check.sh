#!/usr/bin/env bash
# Fast pre-push check for this workspace: formatting, then clippy and tests for only the crates
# the change touches (plus, for tests, the workspace crates that depend on them).
#
# This is NOT the full gate. CI (.github/workflows/ci.yml) runs `cargo test --workspace` and
# clippy over the whole workspace on Linux and macOS; leave the full suite to CI.
#
# Usage:  scripts/check.sh [extra args for the `cargo test` step, passed after `--`]
#         vepo check <delta> [-- <extra args>]      (vepo.toml: check_cmd = "scripts/check.sh")
#
# Environment:
#   CHECK_BASE=<rev>         diff against this revision (default: $VEPO_BASE_OID inside a vepo Slot,
#                            else merge-base with origin/main, else main)
#   CHECK_ALL=1              check the whole workspace regardless of what changed
#   CHECK_DRY_RUN=1          print the commands that would run, run nothing
#   CHECK_CHANGED_FILES=...  newline-separated changed paths; skips git (used by the tests)
# Cargo test children use scratch metrics. The EXIT trap attempts cleanup after
# Cargo returns. A child that outlives Cargo or an abrupt kill may leave scratch data.
#
# Changed paths: everything that differs from the base (committed, staged, unstaged) plus
# untracked files. Mapping (see scripts/check-select.py):
#   crates/<name>/...                          -> that crate
#   Cargo.toml, Cargo.lock, rust-toolchain*,
#   .cargo/, .github/workflows/, vepo.toml,
#   scripts/check.sh, scripts/check-select.py  -> all crates
#   anything else (docs, markdown, other scripts, ...) -> formatting check only
#
# Works with bash 3.2 (macOS) and needs python3 and cargo on PATH.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

DRY="${CHECK_DRY_RUN:-}"
SUMMARY=""
TEST_DATA_DIR=""

now() { python3 -c 'import time; print(time.time())'; }
elapsed() { awk -v a="$1" -v b="$2" 'BEGIN { printf "%.1f", b - a }'; }

START="$(now)"

print_summary() {
  local rc=$?
  if [ -n "$TEST_DATA_DIR" ] && ! rm -rf -- "$TEST_DATA_DIR"; then
    printf 'Could not remove test metrics directory %s\n' "$TEST_DATA_DIR" >&2
  fi
  local end
  end="$(now)"
  echo
  echo "== check summary =="
  if [ -n "$SUMMARY" ]; then printf '%s' "$SUMMARY"; fi
  if [ "$rc" -eq 0 ]; then
    echo "check passed in $(elapsed "$START" "$end")s total"
  else
    echo "check FAILED (exit $rc) after $(elapsed "$START" "$end")s total"
  fi
}
trap print_summary EXIT

# run_step <label> <command...>: time a step, stop the script at the first failure.
run_step() {
  local label="$1"
  shift
  echo
  echo "==> $label: $*"
  if [ -n "$DRY" ]; then
    echo "would run: $*"
    return 0
  fi
  local t0 t1 rc=0 note=""
  t0="$(now)"
  "$@" || rc=$?
  t1="$(now)"
  if [ "$rc" -ne 0 ]; then note=" (FAILED, exit $rc)"; fi
  SUMMARY="${SUMMARY}  ${label}: $(elapsed "$t0" "$t1")s${note}
"
  if [ "$rc" -ne 0 ]; then exit "$rc"; fi
}

# --- changed paths ---------------------------------------------------------------------------
BASE=""
CHANGED=""
ALL="${CHECK_ALL:-}"
if [ -n "${CHECK_CHANGED_FILES:-}" ]; then
  CHANGED="$CHECK_CHANGED_FILES"
  BASE="(CHECK_CHANGED_FILES)"
elif [ -z "$ALL" ]; then
  if [ -n "${CHECK_BASE:-}" ]; then
    BASE="$CHECK_BASE"
  elif [ -n "${VEPO_BASE_OID:-}" ]; then
    BASE="$VEPO_BASE_OID"
  else
    for ref in origin/main main; do
      if git rev-parse --verify --quiet "$ref^{commit}" >/dev/null 2>&1; then
        BASE="$(git merge-base "$ref" HEAD 2>/dev/null || true)"
        if [ -n "$BASE" ]; then break; fi
      fi
    done
  fi
  if [ -z "$BASE" ] || ! git rev-parse --verify --quiet "$BASE^{commit}" >/dev/null 2>&1; then
    echo "check: cannot determine a base revision (set CHECK_BASE=<rev>); checking all crates"
    ALL=1
  else
    # Working tree vs base covers commits since base plus staged and unstaged edits.
    CHANGED="$(
      {
        git -c core.quotepath=off diff --name-only --no-renames "$BASE"
        git -c core.quotepath=off ls-files --others --exclude-standard
      } | sort -u
    )"
  fi
fi
if [ -n "$ALL" ]; then
  echo "check: whole workspace (CHECK_ALL or no base revision)"
else
  echo "check: base $BASE, $(printf '%s\n' "$CHANGED" | grep -c . || true) changed path(s)"
fi

# --- select crates -----------------------------------------------------------------------------
META="$(cargo metadata --format-version 1 --no-deps)"
SELECTION="$(CHECK_ALL_FLAG="$ALL" CHANGED_PATHS="$CHANGED" META_JSON="$META" ROOT_DIR="$ROOT" \
  python3 "$ROOT/scripts/check-select.py")"

CLIPPY_CRATES=""
TEST_CRATES=""
while IFS= read -r line; do
  case "$line" in
    CLIPPY=*) CLIPPY_CRATES="${line#CLIPPY=}" ;;
    TEST=*) TEST_CRATES="${line#TEST=}" ;;
    WHY=*) echo "check: ${line#WHY=}" ;;
  esac
done <<<"$SELECTION"
echo "check: clippy crates: ${CLIPPY_CRATES:-(none)}"
echo "check: test crates:   ${TEST_CRATES:-(none)}"

# --- steps -----------------------------------------------------------------------------------
run_step "fmt" cargo fmt --all -- --check

if [ -n "$CLIPPY_CRATES" ]; then
  CLIPPY_ARGS=()
  for c in $CLIPPY_CRATES; do CLIPPY_ARGS+=(-p "$c"); done
  run_step "clippy" cargo clippy "${CLIPPY_ARGS[@]}" --all-targets -- -D warnings
fi

if [ -n "$TEST_CRATES" ]; then
  if [ -z "$DRY" ]; then
    # Test fixtures can spawn their own Vepo binaries. Keep their events out
    # of the caller's live session or host metrics.
    TEST_DATA_DIR="$(mktemp -d "${TMPDIR:-/tmp}/vepo-check-events.XXXXXXXX")"
    export VEPO_DATA_DIR="$TEST_DATA_DIR"
  fi
  TEST_ARGS=()
  for c in $TEST_CRATES; do TEST_ARGS+=(-p "$c"); done
  if [ "$#" -gt 0 ]; then
    run_step "test" cargo test "${TEST_ARGS[@]}" -- "$@"
  else
    run_step "test" cargo test "${TEST_ARGS[@]}"
  fi
fi
