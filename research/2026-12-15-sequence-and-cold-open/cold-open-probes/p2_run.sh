#!/bin/bash
# Probe 2: spare refill and claim. Usage: p2_run.sh <kind: snap|reflink|pcopy|cp1> <nsamples>
set -u
KIND=$1; N=${2:-5}
REPO=/work/linux; P=/work/p2/$KIND
ms() { echo "$1 $2" | awk '{printf "%.2f", ($2-$1)*1000}'; }
mkdir -p $P /work/p2/out
COMMIT=$(git -C $REPO rev-parse HEAD)
case $KIND in snap) SRC=/work/p2/base; SRCIDX=$REPO/.git/worktrees/base/index ;; *) SRC=/work/seed; SRCIDX=$REPO/.git/worktrees/seed/index ;; esac
status() { # label extra-git-args...   (run in cwd)
  local n=$1; shift
  local r0=$(awk '/^rchar/{print $2}' /proc/$$/io); local a=$EPOCHREALTIME
  local lines=$(git "$@" status --porcelain 2>&1 | wc -l)
  local b=$EPOCHREALTIME; local r1=$(awk '/^rchar/{print $2}' /proc/$$/io)
  echo "$n $(ms $a $b)" >> $OUT; echo "${n}_rchar $((r1-r0))" >> $OUT; echo "${n}_lines $lines" >> $OUT
}
for i in $(seq 1 $N); do
  OUT=/work/p2/out/$KIND.s$i.out; : > $OUT
  SPARE=$P/spare$i; DEST=$P/claimed$i
  sync; sleep 1
  a=$EPOCHREALTIME
  case $KIND in
    snap)    btrfs subvolume snapshot $SRC $SPARE >/dev/null; rc=$? ;;
    reflink) cp -a --reflink=always $SRC $SPARE; rc=$? ;;
    cp1)     cp -a --reflink=never $SRC $SPARE; rc=$? ;;
    pcopy)   mkdir $SPARE && (cd $SRC && find . -type d -print0 | (cd $SPARE && xargs -0 mkdir -p) && find . \( -type f -o -type l \) -print0 | xargs -0 -P8 -n 400 cp -a --reflink=never --parents -t $SPARE); rc=$? ;;
  esac
  b=$EPOCHREALTIME
  echo "refill $(ms $a $b) rc=$rc" >> $OUT
  echo "files $(find $SPARE -type f | wc -l)" >> $OUT
  # let timestamps settle: everything in the spare is at least 2 s old before any index is copied or read
  sleep 2.2
  # claim: rename + private admin dir with copied index
  for MODE in minimal default; do
    A=$REPO/.git/worktrees/p2-$KIND-$i-$MODE
    a=$EPOCHREALTIME
    [ -e $DEST ] || mv $SPARE $DEST
    rm -rf $A; mkdir -p $A
    echo $COMMIT > $A/HEAD; echo ../.. > $A/commondir; echo $DEST/.git > $A/gitdir; echo probe > $A/locked
    cp --reflink=always -p $SRCIDX $A/index
    echo "gitdir: $A" > $DEST/.git
    b=$EPOCHREALTIME
    echo "claim_$MODE $(ms $a $b)" >> $OUT
    cd $DEST
    if [ $MODE = minimal ]; then
      status first_minimal -c core.checkStat=minimal -c core.trustctime=false
      status repeat_minimal -c core.checkStat=minimal -c core.trustctime=false
      status then_default_after_minimal
    else
      status first_default
      status repeat_default
    fi
    cd /
  done
done
echo DONE
