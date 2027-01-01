#!/bin/bash
# Item 1 safety: writes made right after `slot create` returns (watcher still registering) must all be captured, with nothing spurious.
# Usage: i1_safety.sh <vepo> <ntrials> <nend> [prewarm 0|1] [root]
set -u
V=$1; NT=${2:-60}; NE=${3:-20}; PREWARM=${4:-0}; W=${5:-/work/pfv/s1}
REPO=$W/linux; H=$W/state; OUT=$W/out
ms() { echo "$1 $2" | awk '{printf "%.2f", ($2-$1)*1000}'; }
export VEPO_NO_SHIM=1 VEPO_LAZY_SLOT=0 VEPO_SLOT_TRACE=1 VEPO_SKELETON_DIR=$H/sk VEPO_CACHE_DIR=$H/cache VEPO_INDEX_DIR=$H/index VEPO_DEP_CACHE_DIR=$H/deps
[ $PREWARM = 0 ] && export VEPO_SLOT_PREWARM=0
if [ ! -d $REPO ]; then
  mkdir -p $W $OUT; cp -a --reflink=always /work/linux $REPO; rm -rf $REPO/.git/worktrees $REPO/.vepo; git -C $REPO worktree prune
  sleep 2; echo "host status lines: $(git -C $REPO status --porcelain | wc -l)"
  cd $REPO; $V init > $OUT/init.log 2>&1
  git ls-files > $W/tracked.txt
fi
cd $REPO; $V --version; NTRACKED=$(wc -l < $W/tracked.txt)
# warm the pool once, and let its index settle (first git status in a cold Slot rehashes everything)
$V new warmup$$ >/dev/null 2>&1; S=$($V slot create warmup$$); sleep 2; echo "warmup status lines: $(git -C $S status --porcelain | wc -l)"; $V slot remove warmup$$ --drop >/dev/null 2>&1
DELAYS=(0 0 0 0.005 0.02 0.05 0.09 0.12 0.2 0.4)
pick() { local k=$(( ($1 * 7919 + $2 * 104729) % NTRACKED + 1 )) f; while :; do f=$(sed -n "${k}p" $W/tracked.txt); [ -f "$REPO/$f" ] && [ ! -L "$REPO/$f" ] && { echo "$f"; return; }; k=$(( k % NTRACKED + 1 )); done; }  # regular files only: appending through a tracked symlink changes its target
PASS=0; FAIL=0
for t in $(seq 1 $NT); do
  N=s${$}_$t; D=${DELAYS[$((t % 10))]}; MODE=$((t % 3))
  MOD=$(pick $t 1); DEL=$(pick $t 2); MOD2=$(pick $t 3); NEW=drivers/net/ethernet/intel/pfv_new_$t.c; NEWD=pfv_dir_$t/sub/deeper/file.txt; NEW2=sound/soc/codecs/pfv_second_$t.c
  $V new $N >/dev/null 2>&1
  S=$($V slot create $N 2>$OUT/t$t.client.stderr); rc=$?
  [ "$D" != 0 ] && sleep $D
  echo "new $t" > $S/$NEW; echo "// pfv $t" >> $S/$MOD; rm -f $S/$DEL; mkdir -p $S/$(dirname $NEWD) && echo "dir $t" > $S/$NEWD
  cp $S/$MOD $OUT/exp_mod; exp="$NEW|$MOD|$DEL|$NEWD"; log=""
  case $MODE in
    0) log="sync1: $($V slot sync $N 2>&1 | tr '\n' ' ')" ;;
    1) sleep 0.3; log="sync1(after 300ms): $($V slot sync $N 2>&1 | tr '\n' ' ')" ;;
    2) log="no sync" ;;
  esac
  if [ $MODE != 2 ]; then
    # second batch right after the first sync returns
    echo "second $t" > $S/$NEW2; echo "// pfv2 $t" >> $S/$MOD2; cp $S/$MOD2 $OUT/exp_mod2; exp="$exp|$NEW2|$MOD2"
    [ $((t % 2)) = 0 ] && log="$log sync2: $($V slot sync $N 2>&1 | tr '\n' ' ')"
  fi
  stl=$(git -C $S status --porcelain -uall | wc -l)
  a=$EPOCHREALTIME; rem=$($V slot remove $N 2>&1 | tr '\n' ' '); b=$EPOCHREALTIME
  # verify the ref
  err=""
  [ "$($V read $N $NEW 2>&1)" = "new $t" ] || err="$err LOST:$NEW"
  [ "$($V read $N $NEWD 2>&1)" = "dir $t" ] || err="$err LOST:$NEWD"
  $V read $N $MOD 2>/dev/null | cmp -s - $OUT/exp_mod || err="$err LOSTMOD:$MOD"
  $V read $N $DEL >/dev/null 2>&1 && err="$err NOTDELETED:$DEL"
  if [ $MODE != 2 ]; then
    [ "$($V read $N $NEW2 2>&1)" = "second $t" ] || err="$err LOST:$NEW2"
    $V read $N $MOD2 2>/dev/null | cmp -s - $OUT/exp_mod2 || err="$err LOSTMOD:$MOD2"
  fi
  got=$($V diff $N --stat 2>/dev/null | grep ' op(s)$' | grep '|' | sed 's/ *|.*//; s/^ *//' | sort | tr '\n' '|')
  want=$(echo "$exp" | tr '|' '\n' | sort -u | tr '\n' '|')
  [ "$got" = "$want" ] || err="$err PATHSET got=[$got] want=[$want]"
  if [ -z "$err" ]; then PASS=$((PASS+1)); res=PASS; else FAIL=$((FAIL+1)); res="FAIL$err"; fi
  echo "trial$t delay=$D mode=$MODE create_rc=$rc slot_status_lines=$stl remove_ms=$(ms $a $b) $res | $log | $rem" | tee -a $OUT/trials.txt
  cp .vepo/leases/*.stderr.log $OUT/ 2>/dev/null
  $V drop $N >/dev/null 2>&1
done
echo "SAFETY trials=$NT pass=$PASS fail=$FAIL" | tee -a $OUT/trials.txt
# --- leases ended immediately after creation: nothing may be treated as changed
EP=0; EF=0
for t in $(seq 1 $NE); do
  N=e${$}_$t; $V new $N >/dev/null 2>&1
  touch $W/marker; sleep 0.05
  S=$($V slot create $N 2>/dev/null)
  [ $((t % 4)) = 3 ] && sleep 0.05
  a=$EPOCHREALTIME; if [ $((t % 4)) = 2 ]; then rem=$($V slot remove $N --no-capture 2>&1 | tr '\n' ' '); else rem=$($V slot remove $N 2>&1 | tr '\n' ' '); fi; rc=$?; b=$EPOCHREALTIME
  for _ in $(seq 1 100); do pgrep -f "[l]ease start $N " >/dev/null || break; sleep 0.05; done
  ops=$($V diff $N --stat 2>&1 | grep -c ' op(s)$'); touched=$(find $S -newer $W/marker -type f -not -path '*/.git/*' | wc -l); tl=$(find $S -newer $W/marker -type f -not -path '*/.git/*' | head -3 | tr '\n' ' ')
  st=$(git -C $S status --porcelain | wc -l)
  if [ "$ops" = 1 ] && [ $touched = 0 ] && [ $st = 0 ]; then EP=$((EP+1)); res=PASS; else EF=$((EF+1)); res=FAIL; fi   # ops=1: only the "N file(s) changed, 0 op(s)" summary line
  echo "end$t variant=$((t % 4)) remove_ms=$(ms $a $b) rc=$rc stat_lines=$ops files_rewritten=$touched [$tl] released_slot_status_lines=$st $res | $rem | $($V diff $N --stat 2>&1 | tail -1)" | tee -a $OUT/ends.txt
  $V drop $N >/dev/null 2>&1
done
echo "END trials=$NE pass=$EP fail=$EF" | tee -a $OUT/ends.txt
echo DONE
