#!/bin/bash
# Probe 3: time `vepo slot create` on the kernel, cold pool and released-warm Slot.
# Usage: p3_bench.sh <vepo-binary> <tag> <ncold> <nwarm>
set -u
VEPO=$1; TAG=$2; NC=${3:-5}; NW=${4:-6}
W=/work/p3/$TAG; REPO=$W/linux; H=$W/state; OUT=$W/out
ms() { echo "$1 $2" | awk '{printf "%.2f", ($2-$1)*1000}'; }
rm -rf $W; mkdir -p $W $OUT
cp -a --reflink=always /work/linux $REPO
rm -rf $REPO/.git/worktrees
git -C $REPO status --porcelain | wc -l
export VEPO_SKELETON_DIR=$H/sk VEPO_CACHE_DIR=$H/cache VEPO_INDEX_DIR=$H/index VEPO_DEP_CACHE_DIR=$H/deps VEPO_NO_SHIM=1 VEPO_LAZY_SLOT=0 VEPO_SLOT_TRACE=1
cd $REPO
sleep 2
$VEPO init > $OUT/init.log 2>&1; echo "init rc=$?"
wait_gone() { for _ in $(seq 1 200); do pgrep -f "[l]ease start $1 " >/dev/null || pgrep -f "[l]ease start $1\$" >/dev/null || return 0; sleep 0.1; done; echo "WARN daemon for $1 still alive"; }
create() { # label name
  local a=$EPOCHREALTIME
  local p; p=$($VEPO slot create $2 2>$OUT/$1.client.stderr); local rc=$?
  local b=$EPOCHREALTIME
  echo "$1 wall_ms=$(ms $a $b) rc=$rc path=$p start_epoch_us=$(echo $a | tr -d .) end_epoch_us=$(echo $b | tr -d .)" | tee -a $OUT/wall.txt
  sleep 0.3
  cat .vepo/leases/*.stderr.log > $OUT/$1.lease.stderr 2>/dev/null
  SLOT=$p
}
remove() { local a=$EPOCHREALTIME; $VEPO slot remove $1 > $OUT/remove.last 2>&1; local rc=$?; local b=$EPOCHREALTIME; echo "remove_$1 wall_ms=$(ms $a $b) rc=$rc" >> $OUT/remove.txt; wait_gone $1; }
# --- cold pool: nothing under the state directories
for i in $(seq 1 $NC); do
  rm -rf $H; sync; sleep 1
  $VEPO new c$i > /dev/null 2>&1
  create cold$i c$i
  [ $i = 1 ] && { echo "slot files: $(find $SLOT -type f | wc -l)"; (cd $SLOT && git status --porcelain | wc -l); }
  sleep 20   # let the lease's background index prewarm finish before the next timed step
  remove c$i
  cat .vepo/leases/*.stderr.log > $OUT/cold$i.lease.after.stderr 2>/dev/null
  $VEPO drop c$i > /dev/null 2>&1
done
# --- warm: released Slot reopened by the same Delta (pool left from the last cold sample)
$VEPO new w > /dev/null 2>&1
create warmprep w
sleep 20
for i in $(seq 1 $NW); do
  remove w
  sleep 2
  create warm$i w
  sleep 20
done
remove w
ls $H/sk 2>/dev/null | head; du -sh $H 2>/dev/null
echo DONE
