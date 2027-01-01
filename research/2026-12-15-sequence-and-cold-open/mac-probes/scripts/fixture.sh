#!/bin/bash
# Fixture: kernel at pinned commit, case-colliding paths dropped in one commit (as git_workflow_bench.py ensure_fixture).
# Usage: fixture.sh <dir> <url> <commit>
set -eu
R=$1; URL=$2; C=$3
rm -rf $R; git init -q -b main $R; cd $R
git remote add origin $URL
time git fetch -q --depth 1 origin $C
git checkout -q -B main FETCH_HEAD 2>&1 | tail -3 || true
git ls-files | python3 -c '
import sys,collections
seen=collections.defaultdict(list)
for f in sys.stdin.read().splitlines(): seen[f.lower()].append(f)
for g in seen.values():
    if len(g)>1: print("\n".join(g))' > ../$(basename $R).collisions.txt
echo "colliding paths: $(wc -l < ../$(basename $R).collisions.txt)"
if [ -s ../$(basename $R).collisions.txt ] && [ -n "$(git status --porcelain)" ]; then
  tr '\n' '\0' < ../$(basename $R).collisions.txt | xargs -0 git rm -q --cached --
  git -c user.name=bench -c user.email=bench@example.invalid commit -qm "bench fixture: drop case-colliding paths"
  git reset -q --hard; git clean -fdq
fi
git config core.hooksPath /dev/null
echo "HEAD $(git rev-parse HEAD) tracked=$(git ls-files | wc -l) status_lines=$(git status --porcelain | wc -l)"
