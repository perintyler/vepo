#!/bin/bash
cd /work/pfv
B=/work/bin/vepo-new-0c04464; R=/work/pfv/i3/rg-new
for a in "untracked 1 1" "untracked 0 1" "both 0 1"; do echo "######## new $($B --version) :: $a"; bash scripts/i3_retarget.sh $B $R $a; echo; done
for k in 1 2 3 4 5 6 7 8 9 10; do bash scripts/i3_retarget.sh $B $R untracked 0 0 | grep -E "RESULT after-sync-1"; bash scripts/i3_retarget.sh $B $R tracked 0 0 | grep -E "RESULT after-sync-1"; done | sort | uniq -c
B=/work/bin/vepo-old-da5f17b; R=/work/pfv/i3/rg-old
for k in 1 2 3; do bash scripts/i3_retarget.sh $B $R untracked 1 0 | grep -E "RESULT after-sync-1"; done | sort | uniq -c
