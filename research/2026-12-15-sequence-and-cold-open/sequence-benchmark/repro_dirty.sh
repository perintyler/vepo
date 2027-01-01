#!/bin/bash
# Reproduce: untracked file written in a live worker, then retarget to a sibling Delta.
set -u
V=/work/vepo/target/release/vepo
R=/work/inputs/ripgrep-4649aa9700619f94cf9c66876e9549d83420e16c/ripgrep
H=/work/repro-$$; mkdir -p $H
export VEPO_SKELETON_DIR=$H/sk VEPO_CACHE_DIR=$H/cache VEPO_INDEX_DIR=$H/index VEPO_DEP_CACHE_DIR=$H/deps VEPO_NO_SHIM=1 VEPO_LAZY_SLOT=0 VEPO_SLOT_TRACE=1
WAIT=${1:-1}
cd $R
P=rp$$
$V new $P-a >/dev/null
$V edit $P-a crates/core/flags/hiargs.rs --replace "ripgrep requires at least one pattern to execute a search" --with "ripgrep requires at least one pattern to execute a search [core-v1]" >/dev/null
$V fork $P-a $P-b1 >/dev/null
$V edit $P-b1 crates/printer/src/standard.rs --replace "binary file matches (found" --with "binary file matches [printer] (found" >/dev/null
$V fork $P-a $P-w >/dev/null
ROOT=$($V slot create $P-w)
echo "root=$ROOT"
echo "--- log before"; $V log $P-w 2>&1 | head -5
echo "left behind" > $ROOT/untracked-probe.txt
sleep $WAIT
echo "--- log after write + ${WAIT}s"; $V log $P-w 2>&1 | head -6
echo "--- fork b1 -> worker"; $V fork $P-b1 $P-w --force; echo "rc=$?"
echo "--- sync"; $V slot sync $P-w; echo "rc=$?"
echo "--- printer marker count in slot (want 1): $(grep -c '\[printer\]' $ROOT/crates/printer/src/standard.rs)"
echo "--- untracked present: $(ls $ROOT/untracked-probe.txt 2>&1)"
echo "--- log after sync"; $V log $P-w 2>&1 | head -6
echo "--- read printer from ref (want 1): $($V read $P-w crates/printer/src/standard.rs | grep -c '\[printer\]')"
echo "--- read untracked from ref:"; $V read $P-w untracked-probe.txt 2>&1 | head -2
sleep 2
echo "--- second sync"; $V slot sync $P-w; echo "rc=$?"
echo "--- printer marker count after second sync: $(grep -c '\[printer\]' $ROOT/crates/printer/src/standard.rs)"
echo "--- lease stderr tail"; for f in .vepo/leases/*.stderr.log; do tail -8 $f; done 2>/dev/null
$V slot remove $P-w >/dev/null 2>&1; $V drop $P-w $P-b1 $P-a >/dev/null 2>&1; rm -rf $H
