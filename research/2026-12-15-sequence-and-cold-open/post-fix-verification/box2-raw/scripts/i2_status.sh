#!/bin/bash
# Item 2: `git status` inside a live Slot (old and new binary) against a plain git worktree, kernel, interleaved.
# Usage: i2_status.sh <old> <new> <rounds>
set -u
OLD=$1; NEW=$2; N=${3:-15}
W=/work/pfv/i2; OUT=$W/out; rm -rf $W; mkdir -p $OUT
ms() { echo "$1 $2" | awk '{printf "%.2f", ($2-$1)*1000}'; }
export VEPO_NO_SHIM=1 VEPO_LAZY_SLOT=0
setenv() { TAG=$1; H=$W/$TAG/state; REPO=$W/$TAG/linux; case $TAG in old) V=$OLD ;; new) V=$NEW ;; esac
  export VEPO_SKELETON_DIR=$H/sk VEPO_CACHE_DIR=$H/cache VEPO_INDEX_DIR=$H/index VEPO_DEP_CACHE_DIR=$H/deps; }
for TAG in old new git; do mkdir -p $W/$TAG; cp -a --reflink=always /work/linux $W/$TAG/linux; rm -rf $W/$TAG/linux/.git/worktrees $W/$TAG/linux/.vepo; git -C $W/$TAG/linux worktree prune; done
git -C $W/git/linux worktree add -q --detach $W/wt HEAD; echo "worktree rc=$? files=$(find $W/wt -type f | wc -l)"
for TAG in old new; do setenv $TAG; cd $REPO; $V --version; $V init >/dev/null 2>&1; $V new g >/dev/null 2>&1; S=$($V slot create g); echo "$TAG slot=$S rc=$?"; eval "S_$TAG=$S"; done
sleep 3
# settle: first statuses refresh each index (a cold Slot rehashes everything on its first status)
for d in $S_old $S_new $W/wt; do for k in 1 2 3; do a=$EPOCHREALTIME; l=$(git -C $d status --porcelain | wc -l); b=$EPOCHREALTIME; echo "settle $d run$k ms=$(ms $a $b) lines=$l"; done; done
sleep 30   # index prewarm in both leases
echo "leases alive: $(pgrep -fc '[l]ease start g ')"
for d in $S_old $S_new $W/wt; do echo "config $d: untrackedCache=$(git -C $d config core.untrackedCache) fsmonitor=$(git -C $d config core.fsmonitor) checkStat=$(git -C $d config core.checkStat) manyFiles=$(git -C $d config feature.manyFiles) index_version=$(git -C $d ls-files --debug 2>/dev/null | head -0; od -An -tu1 -j4 -N4 $(git -C $d rev-parse --git-path index) | tr -d ' ')"; done
one() { local a=$EPOCHREALTIME; local l; l=$(git -C $2 status --porcelain | wc -l); local b=$EPOCHREALTIME; echo "$1 status_ms=$(ms $a $b) lines=$l" >> $OUT/status.txt; }
for i in $(seq 1 $N); do one old_live$i $S_old; one new_live$i $S_new; one worktree$i $W/wt; done
# same directories with no lease (released Slots): isolates the watcher's cost
for TAG in old new; do setenv $TAG; cd $REPO; $V slot remove g >/dev/null 2>&1; done
sleep 2; echo "leases alive after release: $(pgrep -fc '[l]ease start g ')"
for i in $(seq 1 $N); do one old_released$i $S_old; one new_released$i $S_new; one worktree_b$i $W/wt; done
python3 /work/pfv/scripts/summ.py $OUT/status.txt
echo DONE
