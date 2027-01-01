#!/bin/bash
cd /work/pfv
for a in "new 0 0" "new 3 0" "old 20 0" "old 0 0" "old 20 1"; do set -- $a; B=/work/bin/vepo-old-da5f17b; [ $1 = new ] && B=/work/bin/vepo-new-0c04464; echo "## $a"; bash scripts/i1_remove_probe.sh $B $1 $2 $3; echo; done
