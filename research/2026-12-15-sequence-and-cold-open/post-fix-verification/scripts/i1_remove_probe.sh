#!/bin/bash
# Why does `slot remove` of a cold-created Slot take ~12.7 s with the new binary? Usage: i1_remove_probe.sh <vepo> <tag old|new> <idle-seconds> <status-first 0|1>
set -u
V=$1; TAG=$2; IDLE=$3; STATUS=${4:-0}
W=/work/pfv/i1/$TAG; REPO=$W/linux; H=$W/state
export VEPO_NO_SHIM=1 VEPO_LAZY_SLOT=0 VEPO_SLOT_TRACE=1 VEPO_SKELETON_DIR=$H/sk VEPO_CACHE_DIR=$H/cache VEPO_INDEX_DIR=$H/index VEPO_DEP_CACHE_DIR=$H/deps
ms() { echo "$1 $2" | awk '{printf "%.2f", ($2-$1)*1000}'; }
cd $REPO; rm -rf $H; sync; sleep 1
N=rp$$; $V new $N >/dev/null 2>&1
S=$($V slot create $N); echo "created $S"
[ $STATUS = 1 ] && { sleep 2; a=$EPOCHREALTIME; git -C $S status --porcelain | wc -l; b=$EPOCHREALTIME; echo "first git status ms=$(ms $a $b)"; }
touch $W/marker; sleep $IDLE
( for k in $(seq 1 40); do sleep 0.5; ps -eo pid,ppid,etimes,pcpu,args | grep -E "[g]it .*status|[g]it status|[g]it .*(diff|ls-files|update-index)" | head -3 | sed "s/^/  ps@$k: /"; done ) > $W/ps.log 2>&1 &
a=$EPOCHREALTIME; $V slot remove $N; rc=$?; b=$EPOCHREALTIME
echo "idle=$IDLE status_first=$STATUS slot_remove_ms=$(ms $a $b) rc=$rc"
kill %1 2>/dev/null; sort -u -k5 $W/ps.log | head -6
echo "files in slot rewritten since before idle: $(find $S -newer $W/marker -type f -not -path '*/.git/*' | wc -l); slot status lines now: $(git -C $S status --porcelain | wc -l)"
echo "delta ops: $($V diff $N --stat 2>&1 | head -3 | tr '\n' ' ')"
$V drop $N >/dev/null 2>&1
