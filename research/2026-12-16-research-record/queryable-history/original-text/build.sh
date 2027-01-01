#!/bin/bash
# Only inside a new disposable directory on the rental.
set -eu
case "$PWD" in "$HOME"/work/qh-*.noindex) ;; *) exit 2;; esac
mkdir tmp out src
export TMPDIR="$PWD/tmp" GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null
export GIT_AUTHOR_NAME=Fixture GIT_AUTHOR_EMAIL=test@example.invalid GIT_COMMITTER_NAME=Fixture GIT_COMMITTER_EMAIL=test@example.invalid
export GIT_AUTHOR_DATE=2026-12-16T00:00:00Z GIT_COMMITTER_DATE=2026-12-16T00:00:00Z
{ date -u; sw_vers; uname -m; git --version; cargo --version; rustc -Vv; python3 -V; shasum -a 256 *.py *.patch *.sh baseline.md; } > out/environment.txt
cd src
tar -xf ../base.tar
git init -q
git add -f .
base=$(git write-tree)
test "$base" = 9b377a2f7fe783b076fd111427a031216135116b
for state in B C CO O; do
  git read-tree --reset -u "$base"
  case "$state" in
    C) git apply --index --include=crates/vepo-cli/src/main.rs --include=crates/vepo-mcp/src/lib.rs ../m.patch ;;
    CO) git apply --index --include='crates/*/src/*' ../m.patch ;;
    O) git apply --index --include='crates/vepo-project/src/*' ../m.patch ;;
  esac
  tree=$(git write-tree)
  id=$(echo "$state" | git commit-tree "$tree")
  git update-ref HEAD "$id"
  test -z "$(git status --porcelain)"
  cargo build -j 3 --locked --offline --bin vepo
  cp target/debug/vepo "../$state"
  "../$state" --version | grep "$(git rev-parse --short=7 HEAD), clean"
  { echo "$id $tree"; git diff --name-only "$base" "$tree"; shasum -a 256 "../$state" Cargo.lock; "../$state" --version; } > "../out/$state.build"
done
