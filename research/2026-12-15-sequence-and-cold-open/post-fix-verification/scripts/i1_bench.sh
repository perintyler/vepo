#!/bin/bash
# Item 1: `vepo slot create` on the kernel, cold pool and released-warm Slot, old vs new interleaved.
# Usage: i1_bench.sh <old-bin> <new-bin> <ncold> <nwarm> [root]
set -u
OLD=$1; NEW=$2; NC=${3:-7}; NW=${4:-7}; ROOT=${5:-/work/pfv/i1}
ms() { echo "$1 $2" | awk '{printf "%.2f", ($2-$1)*1000}'; }
rm -rf $ROOT; mkdir -p $ROOT
export VEPO_NO_SHIM=1 VEPO_LAZY_SLOT=0 VEPO_SLOT_TRACE=1
setenv() { # tag
  TAG=$1; W=$ROOT/$TAG; REPO=$W/linux; H=$W/state; OUT=$W/out
  case $TAG in old) V=$OLD ;; new) V=$NEW ;; esac
  export VEPO_SKELETON_DIR=$H/sk VEPO_CACHE_DIR=$H/cache VEPO_INDEX_DIR=$H/index VEPO_DEP_CACHE_DIR=$H/deps
  cd $REPO 2>/dev/null
}
for TAG in old new; do
  setenv $TAG; mkdir -p $W $OUT
  cp -a --reflink=always /work/linux $REPO
  rm -rf $REPO/.git/worktrees $REPO/.vepo
  cd $REPO; git worktree prune; echo "$TAG host status lines: $(git status --porcelain | wc -l)"
done
sleep 2
for TAG in old new; do setenv $TAG; $V --version; $V init > $OUT/init.log 2>&1; echo "$TAG init rc=$?"; done
wait_gone() { for _ in $(seq 1 300); do pgrep -f "[l]ease start $1 " >/dev/null || return 0; sleep 0.1; done; echo "WARN daemon for $1 still alive"; }
create() { # label name
  local a=$EPOCHREALTIME
  local p; p=$($V slot create $2 2>$OUT/$1.client.stderr); local rc=$?
  local b=$EPOCHREALTIME
  echo "$1 wall_ms=$(ms $a $b) rc=$rc path=$p" | tee -a $OUT/wall.txt
  SLOT=$p; LABEL=$1
}
savelog() { cat .vepo/leases/*.stderr.log > $OUT/$LABEL.lease.stderr 2>/dev/null; }
remove() { local a=$EPOCHREALTIME; $V slot remove $1 > $OUT/remove.last 2>&1; local rc=$?; local b=$EPOCHREALTIME; echo "remove_$1 wall_ms=$(ms $a $b) rc=$rc" >> $OUT/remove.txt; wait_gone $1; }
# --- cold pool: nothing under the state directories
for i in $(seq 1 $NC); do
  for TAG in old new; do
    setenv $TAG
    rm -rf $H; sync; sleep 1
    $V new c$i > /dev/null 2>&1
    create cold$i c$i
    if [ $i = 1 ]; then echo "$TAG slot files: $(find $SLOT -type f | wc -l)"; sleep 2; echo "$TAG slot git status lines: $(cd $SLOT && git status --porcelain | wc -l) head=$(cd $SLOT && git rev-parse HEAD)"; fi
    sleep 20   # let the lease's background index prewarm finish before the next timed step
    savelog
    PID=$(pgrep -f "[l]ease start c$i " | head -1); [ -n "$PID" ] && echo "cold$i rss_kb=$(awk '/VmRSS/{print $2}' /proc/$PID/status) hwm_kb=$(awk '/VmHWM/{print $2}' /proc/$PID/status)" >> $OUT/rss.txt
    remove c$i
    $V drop c$i > /dev/null 2>&1
  done
done
# --- warm: released Slot reopened by the same Delta (pool left from the last cold sample)
for TAG in old new; do setenv $TAG; $V new w > /dev/null 2>&1; create warmprep w; done
sleep 20
for i in $(seq 1 $NW); do
  for TAG in old new; do
    setenv $TAG
    remove w
    sleep 2
    create warm$i w
    [ $i = 1 ] && { sleep 2; echo "$TAG warm slot git status lines: $(cd $SLOT && git status --porcelain | wc -l)"; }
    sleep 12
    savelog
  done
done
for TAG in old new; do setenv $TAG; remove w; du -sh $H 2>/dev/null; done
echo DONE
