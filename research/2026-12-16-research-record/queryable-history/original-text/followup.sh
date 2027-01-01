#!/bin/bash
set -eu
case "$PWD" in "$HOME"/work/qh-*.noindex) ;; *) exit 2;; esac
mkdir next
export TMPDIR="$PWD/tmp" GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null
export GIT_AUTHOR_NAME=Fixture GIT_AUTHOR_EMAIL=test@example.invalid GIT_COMMITTER_NAME=Fixture GIT_COMMITTER_EMAIL=test@example.invalid
export GIT_AUTHOR_DATE=2026-12-16T00:00:00Z GIT_COMMITTER_DATE=2026-12-16T00:00:00Z
{ date -u; sw_vers; uname -m; git --version; cargo --version; rustc -Vv; python3 -V; shasum -a 256 *.py *.patch *.sh followup.md; } > next/environment.txt
cp out/*.build next/
cd src
base=9b377a2f7fe783b076fd111427a031216135116b
for state in MPL MPLW; do
  git read-tree --reset -u "$base"
  git apply --index "../$state.patch"
  tree=$(git write-tree)
  id=$(echo "$state" | git commit-tree "$tree")
  git update-ref HEAD "$id"
  test -z "$(git status --porcelain)"
  cargo build -j 3 --locked --offline --bin vepo
  cp target/debug/vepo "../$state"
  "../$state" --version | grep "$(git rev-parse --short=7 HEAD), clean"
  { echo "$id $tree"; git diff --name-only "$base" "$tree"; shasum -a 256 "../$state" Cargo.lock; "../$state" --version; } > "../next/$state.build"
done
cd ..
python3 -B collect2.py
cd next
shasum -a 256 * > ../digest && mv ../digest SHA256SUMS
