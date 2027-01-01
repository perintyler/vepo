#!/bin/bash
set -eu
cd "$(dirname "$0")";M=$PWD
export VEPO_SKELETON_DIR="$M/pool" VEPO_DATA_DIR="$M/data" VEPO_EVENTS=off CARGO_TARGET_DIR="$M/build" CARGO_BUILD_JOBS=5 RUST_TEST_THREADS=2
export PATH="$HOME/work/m.noindex/tools/node/bin:$M:$PATH"
fixture_env() {
  export CARGO_HOME="$HOME/.cargo" RUSTUP_HOME="$HOME/.rustup" HOME="$M/fixture-home"
  mkdir -p "$HOME"
  unset VEPO_SKELETON_DIR VEPO_DATA_DIR VEPO_EVENTS
  node --version
}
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
  control)
    if ! test -s "$M/control"; then "$M/vepo" -C "$M/repo" slot create sync-control > "$M/control"; fi
    cd "$(cat "$M/control")"
    git status --short
    echo "control $(git rev-parse HEAD)"
    fixture_env
    cargo test -p vepo-cli --test e2e -- phase6_gitlink ;;
  full)
    fixture_env
    cargo test -p vepo-project -p vepo-cli -p vepo-mcp --no-fail-fast ;;
esac
date -u
