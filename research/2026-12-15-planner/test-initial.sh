#!/bin/bash
set -eu
cd "$(dirname "$0")";M=$PWD
export VEPO_SKELETON_DIR="$M/pool" VEPO_DATA_DIR="$M/data" VEPO_EVENTS=off CARGO_TARGET_DIR="$M/build" CARGO_BUILD_JOBS=5 RUST_TEST_THREADS=2
export PATH="$M:$PATH"
unset VEPO_DELTA VEPO_TASK GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE
date -u
cd "$(cat slot)"
echo "revision $(git rev-parse HEAD)"
git diff --check
case "$1" in
  check)
    cargo fmt --all
    "$M/vepo" -C "$M/repo" slot sync sync-review
    "$M/vepo" -C "$M/repo" diff sync-review --stat
    "$M/vepo" -C "$M/repo" check sync-review -- slot_transition ;;
  focused)
    cargo test -p vepo-project --lib reconcile
    cargo test -p vepo-cli --test lifecycle_chaos -- slot_transition
    cargo test -p vepo-cli --test slot_index --test workspace_switch --test local_file_safety
    ;;
  full)
    cargo test -p vepo-project -p vepo-cli -p vepo-mcp --no-fail-fast ;;
esac
date -u
