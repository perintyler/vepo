#!/bin/bash
# Item 3: retarget a Slot with pending writes. Usage: i3_retarget.sh <vepo> <repo> <mode: untracked|tracked|both> <wait-seconds> <twice: 0|1> [presync 0|1]
set -u -o pipefail  # rc= values below are the vepo exit code
V=$1; R=$2; MODE=$3; WAIT=$4; TWICE=${5:-0}; PRESYNC=${6:-0}
H=/work/pfv/i3/state-$$; mkdir -p $H
export VEPO_SKELETON_DIR=$H/sk VEPO_CACHE_DIR=$H/cache VEPO_INDEX_DIR=$H/index VEPO_DEP_CACHE_DIR=$H/deps VEPO_NO_SHIM=1 VEPO_LAZY_SLOT=0 VEPO_SLOT_TRACE=1
cd $R
P=rp$$
FA=crates/core/flags/hiargs.rs; FB=crates/printer/src/standard.rs; FC=crates/searcher/src/lib.rs; FT=crates/core/main.rs
$V new $P-a >/dev/null
$V edit $P-a $FA --replace "ripgrep requires at least one pattern to execute a search" --with "ripgrep requires at least one pattern to execute a search [core-v1]" >/dev/null
$V fork $P-a $P-b1 >/dev/null
$V edit $P-b1 $FB --replace "binary file matches (found" --with "binary file matches [printer] (found" >/dev/null
$V fork $P-a $P-b2 >/dev/null
$V edit $P-b2 $FC --replace "use crate::" --with "/*[searcher]*/ use crate::" >/dev/null 2>&1 || echo "WARN edit b2 failed"
$V fork $P-a $P-w >/dev/null
ROOT=$($V slot create $P-w)
echo "mode=$MODE wait=$WAIT twice=$TWICE presync=$PRESYNC root=$ROOT"
case $MODE in untracked|both) echo "left behind" > $ROOT/untracked-probe.txt ;; esac
case $MODE in tracked|both) echo "// tracked-probe" >> $ROOT/$FT ;; esac
[ "$WAIT" != 0 ] && sleep $WAIT
[ $PRESYNC = 1 ] && { echo "--- presync: $($V slot sync $P-w 2>&1) rc=$?"; }
check() { # label, target delta (b1|b2)
  local want_b1=0 want_b2=0; [ $2 = b1 ] && want_b1=1; [ $2 = b2 ] && want_b2=1
  local d_a=$(grep -c '\[core-v1\]' $ROOT/$FA) d_b1=$(grep -c '\[printer\]' $ROOT/$FB) d_b2=$(grep -c '\[searcher\]' $ROOT/$FC)
  local r_a=$($V read $P-w $FA | grep -c '\[core-v1\]') r_b1=$($V read $P-w $FB | grep -c '\[printer\]') r_b2=$($V read $P-w $FC | grep -c '\[searcher\]')
  local d_u=$([ -f $ROOT/untracked-probe.txt ] && echo 1 || echo 0) r_u=$($V read $P-w untracked-probe.txt 2>/dev/null | grep -c 'left behind')
  local d_t=$(grep -c 'tracked-probe' $ROOT/$FT) r_t=$($V read $P-w $FT | grep -c 'tracked-probe')
  [ $want_b2 = 1 ] && d_b2=$([ $d_b2 -gt 0 ] && echo 1 || echo 0) && r_b2=$([ $r_b2 -gt 0 ] && echo 1 || echo 0)
  local agree=yes; [ "$d_a$d_b1$d_b2$d_u$d_t" = "$r_a$r_b1$r_b2$r_u$r_t" ] || agree=NO
  local target_ok=yes; [ "$d_a" = 1 ] && [ "$d_b1" = "$want_b1" ] && [ "$d_b2" = "$want_b2" ] && [ "$r_b1" = "$want_b1" ] && [ "$r_b2" = "$want_b2" ] || target_ok=NO
  # full-tree agreement: every file git reports as changed in the Slot must equal the ref's content
  local mism=0
  while read -r f; do [ -z "$f" ] && continue; if [ -f "$ROOT/$f" ]; then $V read $P-w "$f" 2>/dev/null | cmp -s - "$ROOT/$f" || { mism=$((mism+1)); echo "   MISMATCH dir-vs-ref: $f"; }; else $V read $P-w "$f" >/dev/null 2>&1 && { mism=$((mism+1)); echo "   MISSING in dir but in ref: $f"; }; fi; done < <(cd $ROOT && git status --porcelain -uall | cut -c4-)
  for f in $($V diff $P-w --stat 2>/dev/null | grep -oE '^[ ]*[A-Za-z0-9_./-]+\.(rs|txt)' | tr -d ' '); do [ -f "$ROOT/$f" ] && { $V read $P-w "$f" | cmp -s - "$ROOT/$f" || { mism=$((mism+1)); echo "   MISMATCH ref-vs-dir: $f"; }; }; done
  echo "RESULT $1 target=$2 dir[a,b1,b2,untracked,tracked]=$d_a,$d_b1,$d_b2,$d_u,$d_t ref=$r_a,$r_b1,$r_b2,$r_u,$r_t dir_ref_agree=$agree target_applied=$target_ok mismatches=$mism"
  echo "   slot git status: $(cd $ROOT && git status --porcelain | tr '\n' ';')"
}
echo "--- fork b1 -> w --force: $($V fork $P-b1 $P-w --force 2>&1 | tr '\n' ' ') rc=$?"
echo "--- sync: $($V slot sync $P-w 2>&1 | tr '\n' ' ') rc=$?"
check after-sync-1 b1
if [ $TWICE = 1 ]; then
  case $MODE in untracked|both) echo "left behind 2" > $ROOT/untracked-probe2.txt ;; esac
  case $MODE in tracked|both) echo "// tracked-probe 2" >> $ROOT/$FT ;; esac
  [ "$WAIT" != 0 ] && sleep $WAIT
  echo "--- fork b2 -> w --force: $($V fork $P-b2 $P-w --force 2>&1 | tr '\n' ' ') rc=$?"
  echo "--- fork b1 -> w --force (again, before any sync): $($V fork $P-b1 $P-w --force 2>&1 | tr '\n' ' ') rc=$?"
  echo "--- fork b2 -> w --force: $($V fork $P-b2 $P-w --force 2>&1 | tr '\n' ' ') rc=$?"
  echo "--- sync: $($V slot sync $P-w 2>&1 | tr '\n' ' ') rc=$?"
  check after-sync-2 b2
  echo "   probe2 in dir: $(ls $ROOT/untracked-probe2.txt 2>&1 | tr '\n' ' ') ref: $($V read $P-w untracked-probe2.txt 2>&1 | head -1)"
fi
sleep 2
echo "--- later sync: $($V slot sync $P-w 2>&1 | tr '\n' ' ') rc=$?"
check after-late-sync $([ $TWICE = 1 ] && echo b2 || echo b1)
echo "--- lease stderr tail"; tail -5 .vepo/leases/*.stderr.log 2>/dev/null | grep -v '^$' | tail -8
$V slot remove $P-w >/dev/null 2>&1; $V drop $P-w $P-b1 $P-b2 $P-a >/dev/null 2>&1; rm -rf $H
