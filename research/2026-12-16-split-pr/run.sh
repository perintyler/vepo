#!/bin/bash
set -eu
umask 077
cd "$(dirname "$0")"
root="$PWD"
case "$1" in control|first|combined|moved) cell=$1;; *) exit 2;; esac
echo "$2  $cell.tar" | shasum -a 256 -c -
mkdir "$cell" "$cell-tmp" "$cell-home"
export TMPDIR="$root/$cell-tmp/" CARGO_HOME="$HOME/.cargo" RUSTUP_HOME="$HOME/.rustup"
export HOME="$root/$cell-home" VEPO_DATA_DIR="$HOME/vepo-data"
export CARGO_TARGET_DIR="$root/target" CARGO_BUILD_JOBS=3 CARGO_PROFILE_DEV_DEBUG=0 CARGO_PROFILE_TEST_DEBUG=0 CARGO_INCREMENTAL=0
export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null GIT_AUTHOR_NAME=Evaluator GIT_COMMITTER_NAME=Evaluator GIT_AUTHOR_EMAIL=review@example.invalid GIT_COMMITTER_EMAIL=review@example.invalid
cd "$cell"
tar -xf "../$cell.tar"
export GIT_INDEX_FILE="$root/$cell.index"
git init -q --bare "$root/$cell.git"
git --git-dir="$root/$cell.git" --work-tree="$PWD" add -f -A
actual=$(git --git-dir="$root/$cell.git" --work-tree="$PWD" write-tree)
unset GIT_INDEX_FILE
echo "checked tree $actual expected $3"
test "$actual" = "$3" || exit 3
cargo --version; rustc --version
if [ "$cell" != control ]; then
  for p in vepo-cli vepo-project vepo-core vepo-direct vepo-git vepo-lift vepo-mcp; do
    cargo clean --offline -p "$p" >/dev/null
  done
  if cargo fmt --all -- --check; then echo FMT_PASS; else echo FMT_FAIL; fi
fi
if [ "$cell" = control ]; then
  cargo test --offline --locked -p vepo-cli --test workspace_switch -- switch_reconciliation --test-threads=2 || echo 'control returned nonzero'
else
  cargo test --offline --locked -p vepo-cli --test workspace_switch -- --test-threads=2 || echo 'workspace_switch returned nonzero'
  cargo test --offline --locked -p vepo-project --lib -- reconcile --test-threads=2 || echo 'reconcile returned nonzero'
  if [ "$cell" = moved ]; then
    cargo test --offline --locked -p vepo-cli --test publication_race -- workspace_publication:: --test-threads=2 || echo 'publication returned nonzero'
  fi
fi
shasum -a 256 "$CARGO_TARGET_DIR/debug/vepo"
echo "DONE $cell"
