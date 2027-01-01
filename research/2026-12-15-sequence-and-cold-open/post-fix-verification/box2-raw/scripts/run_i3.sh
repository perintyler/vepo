#!/bin/bash
# Item 3 driver: old then new, all variations.
cd /work/pfv
if [ ! -d i3/ripgrep ]; then mkdir -p i3; git clone -q --depth 1 --branch 14.1.1 https://github.com/BurntSushi/ripgrep i3/ripgrep; fi
for TAG in old new; do
  B=/work/bin/vepo-old-da5f17b; [ $TAG = new ] && B=/work/bin/vepo-new-0c04464
  R=/work/pfv/i3/rg-$TAG; rm -rf $R; cp -a i3/ripgrep $R; (cd $R && VEPO_NO_SHIM=1 $B init >/dev/null 2>&1)
  for a in "untracked 1 0" "untracked 0 0" "tracked 1 0" "tracked 0 0" "both 1 1" "both 0 1" "untracked 1 0 1"; do
    echo "######## $TAG $($B --version) :: $a"; bash scripts/i3_retarget.sh $B $R $a; echo
  done
done
