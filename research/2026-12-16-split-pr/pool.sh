#!/bin/bash
set -eu
umask 077
cd "$(dirname "$0")"
root="$PWD"
cell=combined
export TMPDIR="$root/$cell-tmp/" CARGO_HOME="$HOME/.cargo" RUSTUP_HOME="$HOME/.rustup"
export HOME="$root/$cell-home" VEPO_DATA_DIR="$HOME/vepo-data"
export CARGO_TARGET_DIR="$root/target" CARGO_BUILD_JOBS=3 CARGO_PROFILE_DEV_DEBUG=0 CARGO_PROFILE_TEST_DEBUG=0 CARGO_INCREMENTAL=0
export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null GIT_AUTHOR_NAME=Evaluator GIT_COMMITTER_NAME=Evaluator GIT_AUTHOR_EMAIL=review@example.invalid GIT_COMMITTER_EMAIL=review@example.invalid
cd "$cell"
export GIT_INDEX_FILE="$root/$cell.index"
git --git-dir="$root/$cell.git" --work-tree="$PWD" add -f -A
actual=$(git --git-dir="$root/$cell.git" --work-tree="$PWD" write-tree)
unset GIT_INDEX_FILE
echo "checked tree $actual expected 2214dc80ca6ee0c7182f06d815829cb2202ba0e1"
test "$actual" = "2214dc80ca6ee0c7182f06d815829cb2202ba0e1" || exit 3
cargo --version; rustc --version
if [ "$cell" != control ]; then
  for p in vepo-cli vepo-project vepo-core vepo-direct vepo-git vepo-lift vepo-mcp; do
    cargo clean --offline -p "$p" >/dev/null
  done
fi
cargo test --offline --locked -p vepo-project --lib -- pool_reconciliation --test-threads=2
