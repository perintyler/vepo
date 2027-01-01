#!/bin/bash
set -euo pipefail
cd "$W"
m=$(git -C "$ROOT" rev-parse origin/main)
t=$(git -C "$ROOT" merge-tree --write-tree "$m" "$B")
echo "$m" > combined-main
echo "$t" > combined-tree
echo "main $m + PR45 $B = $t"
git -C "$ROOT" diff --name-only "$B" "$t" -- crates > upstream
cat names upstream | sort -u > combined-files
while read -r p;do
 mkdir -p "latest/$(dirname "$p")"
 if grep -Fqx "$p" upstream;then
  git -C "$ROOT" show "$B:$p" > ancestor
  git -C "$ROOT" show "$t:$p" > newest
  git merge-file -p "$L/$p" ancestor newest > "latest/$p"
 else
  cp "$L/$p" "latest/$p"
 fi
done < combined-files
(cd latest; shasum -a 256 $(cat ../combined-files) > "$D/combined.sha256"; COPYFILE_DISABLE=1 tar -czf ../edit.tgz -T ../combined-files)
M=$(cat remote)
scp -F "$C" -qo BatchMode=yes "$W/test-remote" "$W/edit.tgz" "rmac:$M/"
"$W/rmac" "cd '$M' && tar -xzf edit.tgz -C \"\$(cat slot)\";cd \"\$(cat slot)\"; shasum -a 256 -c -" < "$D/combined.sha256"
