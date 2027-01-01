#!/bin/bash
# Item 5 correctness for btrfs-snapshot Slots on the kernel. Run after i5_bench.sh (uses its repo and seed). Usage: i5_correct.sh <vepo>
set -u
V=$1; W=/work/pfv/i5; REPO=$W/linux; SEEDS=$W/seeds; OUT=$W/out; H=$W/state-corr
export VEPO_NO_SHIM=1 VEPO_LAZY_SLOT=0 VEPO_SLOT_TRACE=1 VEPO_SLOT_PREWARM=0
export VEPO_SKELETON_DIR=$H/sk VEPO_CACHE_DIR=$H/cache VEPO_INDEX_DIR=$H/index VEPO_DEP_CACHE_DIR=$H/deps VEPO_BTRFS_SNAPSHOT=1 VEPO_BTRFS_SEED_DIR=$SEEDS
ms() { echo "$1 $2" | awk '{printf "%.2f", ($2-$1)*1000}'; }
ok() { echo "  PASS $*"; }; bad() { echo "  FAIL $*"; }
chk() { if [ "$2" = "$3" ]; then ok "$1"; else bad "$1: got [$2] want [$3]"; fi; }
cd $REPO; rm -rf $H; $V --version
BASE=$(git rev-parse HEAD); TREE=$(git rev-parse HEAD^{tree}); SEED=$SEEDS/$TREE
seedsum() { (cd $SEED && find . -type f -print0 | sort -z | xargs -0 sha1sum | sha1sum | cut -c1-40; find . -printf '%p %m %s %T@ %i\n' | sort | sha1sum | cut -c1-40) | tr '\n' ' '; }
SUM0=$(seedsum); echo "seed sum before: $SUM0"
issnap() { [ -f $1/.vepo-slot-btrfs ] && [ "$(stat -c %i $1)" = 256 ] && echo snapshot || echo native; }
EF=lib/crc/crc32-main.c; DF=COPYING; MF=scripts/Makefile.lib; NF=pfv/new/added.txt
echo "## 1. Delta with an edit, a deletion, an added file and a mode change, opened cold from the seed"
$V new m0 >/dev/null; S=$($V slot create m0); echo "  helper slot: $(issnap $S)"; chmod +x $S/$MF; echo "  $($V slot sync m0 2>&1)"; $V slot remove m0 >/dev/null 2>&1
echo "  mode-change delta ops: $($V diff m0 --ops-only 2>&1 | tr '\n' ' ')"
$V fork m0 e1 >/dev/null
$V edit e1 $EF --replace "#include <linux/crc32.h>" --with "#include <linux/crc32.h> /* pfv-edit */" >/dev/null; echo "  edit rc=$?"
$V rm e1 $DF >/dev/null; echo "  rm rc=$?"
echo "added by delta" > /tmp/pfv_added.txt; $V edit e1 $NF --file /tmp/pfv_added.txt >/dev/null; echo "  add rc=$?"
$V drop m0 >/dev/null 2>&1; rm -rf $H; sync; sleep 1     # cold pool
a=$EPOCHREALTIME; S=$($V slot create e1); rc=$?; b=$EPOCHREALTIME; st=$(git -C $S status --porcelain -uall); c=$EPOCHREALTIME
echo "  create_ms=$(ms $a $b) status_ms=$(ms $b $c) rc=$rc kind=$(issnap $S)"
chk "slot is a btrfs snapshot" "$(issnap $S)" snapshot
chk "git status is exactly the Delta's changes" "$(echo "$st" | sort | tr '\n' ';')" "$(printf ' D %s\n M %s\n M %s\n?? %s\n' $DF $EF $MF $NF | sort | tr '\n' ';')"
chk "HEAD is the base commit" "$(git -C $S rev-parse HEAD)" "$BASE"
chk "index equals base tree (nothing staged)" "$(git -C $S diff --cached --name-only HEAD | wc -l)" 0
chk "index entry count equals base" "$(git -C $S ls-files | wc -l)" "$(git -C $REPO ls-files | wc -l)"
chk "index content equals host index (ls-files -s)" "$(git -C $S ls-files -s | sha1sum)" "$(git -C $REPO ls-files -s | sha1sum)"
chk "edit applied" "$(grep -c 'pfv-edit' $S/$EF)" 1
chk "edited file equals vepo read" "$($V read e1 $EF | sha1sum)" "$(sha1sum < $S/$EF)"
chk "deletion applied" "$([ -e $S/$DF ] && echo present || echo gone)" gone
chk "added file applied" "$(cat $S/$NF 2>&1)" "added by delta"
chk "mode change applied" "$(stat -c %a $S/$MF)" "$(stat -c %a $REPO/$MF | sed 's/6/7/;s/4/5/g')"
chk "git sees mode change old/new" "$(git -C $S diff -- $MF | grep -E '^(old|new) mode' | tr '\n' ' ')" "old mode 100644 new mode 100755 "
echo "  whole-tree compare against the host checkout (expect only the 4 Delta paths):"
diff -rq --no-dereference -x .git -x .vepo -x '.vepo-*' $REPO $S 2>&1 | sed 's/^/    /' | head -12
chk "whole-tree diff line count" "$(diff -rq --no-dereference -x .git -x .vepo -x '.vepo-*' $REPO $S 2>&1 | wc -l)" 3
echo "  file modes differing from host (expect 1): $(cd $REPO && git ls-files | head -100000 | while read -r f; do [ -e "$S/$f" ] && [ "$(stat -c %a "$f")" != "$(stat -c %a "$S/$f")" ] && echo "$f"; done | tr '\n' ' ')"
echo "  slot .git: $(ls -la $S/.git | awk '{print $9,$10,$11}' | tr '\n' ' ')"
echo "  slot .git/config: $(cat $S/.git/config | tr '\n' ' ')"
echo "  untracked marker files visible to git: $(git -C $S status --porcelain --ignored | grep -c vepo)"
echo "  lease phases: $(grep -h vepo-slot-phase .vepo/leases/*.stderr.log | tr '\n' ' ')"
echo "## 2. writes in a snapshot Slot are captured; two Slots from one seed are isolated; seed untouched"
$V new p2 >/dev/null; S2=$($V slot create p2); echo "  second slot $S2 kind=$(issnap $S2)"
chk "second slot is a btrfs snapshot" "$(issnap $S2)" snapshot
chk "second slot clean" "$(git -C $S2 status --porcelain | wc -l)" 0
echo "only in slot 1" > $S/pfv_iso.txt; echo "// iso" >> $S/kernel/fork.c; rm $S/README
chk "untracked write not in slot 2" "$([ -e $S2/pfv_iso.txt ] && echo leaked || echo isolated)" isolated
chk "tracked write not in slot 2" "$(grep -c '^// iso' $S2/kernel/fork.c)" 0
chk "deletion not in slot 2" "$([ -e $S2/README ] && echo present || echo gone)" present
chk "nothing in seed" "$([ -e $SEED/pfv_iso.txt ] && echo leaked || echo clean)$(grep -c '^// iso' $SEED/kernel/fork.c)$([ -e $SEED/README ] && echo ok)" clean0ok
chk "slot 2 still clean" "$(git -C $S2 status --porcelain | wc -l)" 0
echo "  sync slot 1: $($V slot sync e1 2>&1)"
chk "slot write captured in ref" "$($V read e1 pfv_iso.txt 2>&1)" "only in slot 1"
chk "slot tracked edit captured" "$($V read e1 kernel/fork.c | grep -c '^// iso')" 1
chk "slot deletion captured" "$($V read e1 README >/dev/null 2>&1; echo $?)" 1
echo "slot2 write" > $S2/pfv_two.txt; sleep 0.4; echo "  sync slot 2: $($V slot sync p2 2>&1)"
chk "slot 2 write captured (watcher live)" "$($V read p2 pfv_two.txt 2>&1)" "slot2 write"
chk "slot 2 write not in slot 1" "$([ -e $S/pfv_two.txt ] && echo leaked || echo isolated)" isolated
echo "  direct write to seed: $( (echo x > $SEED/pfv_should_fail.txt) 2>&1 | tr '\n' ' ') exists=$([ -e $SEED/pfv_should_fail.txt ] && echo YES || echo no)"
echo "## 3. release and reopen: a released snapshot Slot reused by another Delta"
$V slot remove e1 >/dev/null 2>&1; $V slot remove p2 >/dev/null 2>&1
$V new r3 >/dev/null; a=$EPOCHREALTIME; S3=$($V slot create r3); b=$EPOCHREALTIME; echo "  reopen create_ms=$(ms $a $b) path=$S3 kind=$(issnap $S3)"
chk "reused slot is clean for the new Delta" "$(git -C $S3 status --porcelain -uall | tr '\n' ';')" ""
chk "reused slot tree equals host" "$(diff -rq --no-dereference -x .git -x .vepo -x '.vepo-*' $REPO $S3 2>&1 | wc -l)" 0
$V slot remove r3 >/dev/null 2>&1
a=$EPOCHREALTIME; S3=$($V slot create e1); b=$EPOCHREALTIME; st=$(git -C $S3 status --porcelain -uall | sort | tr '\n' ';')
echo "  reopen e1 create_ms=$(ms $a $b); status: $st"
chk "reopened e1 shows its 7 changes" "$(echo "$st" | tr ';' '\n' | grep -c .)" 7
$V slot remove e1 >/dev/null 2>&1
echo "## 4. same tree, different commit: the seed is keyed by tree"
git -C $REPO -c user.email=t@example.com -c user.name=t commit -q --allow-empty -m "same tree"; NEWHEAD=$(git -C $REPO rev-parse HEAD)
rm -rf $H; $V new t4 >/dev/null; S4=$($V slot create t4)
chk "new commit with same tree uses the seed" "$(issnap $S4)" snapshot
chk "HEAD is the new commit" "$(git -C $S4 rev-parse HEAD)" "$NEWHEAD"
chk "status clean" "$(git -C $S4 status --porcelain | wc -l)" 0
$V slot remove t4 >/dev/null 2>&1; git -C $REPO reset -q --soft $BASE
echo "## 5. different tree with no seed: falls back"
git -C $REPO -c user.email=t@example.com -c user.name=t commit -q --allow-empty -m tmp; echo x > $REPO/pfv_newtree.txt; git -C $REPO add pfv_newtree.txt; git -C $REPO -c user.email=t@example.com -c user.name=t commit -q -m "new tree"
rm -rf $H; $V new n5 >/dev/null; a=$EPOCHREALTIME; S5=$($V slot create n5); rc=$?; b=$EPOCHREALTIME
echo "  create_ms=$(ms $a $b) rc=$rc"
chk "no seed for this tree: native path" "$(issnap $S5)" native
sleep 2; chk "status clean" "$(git -C $S5 status --porcelain | wc -l)" 0
chk "has the new file" "$(cat $S5/pfv_newtree.txt)" x
$V slot remove n5 >/dev/null 2>&1; git -C $REPO reset -q --hard $BASE; $V drop n5 t4 r3 p2 >/dev/null 2>&1
echo "## 6. enabled but empty seed directory: falls back"
rm -rf $H; export VEPO_BTRFS_SEED_DIR=$W/seeds-empty; mkdir -p $W/seeds-empty
$V new f6 >/dev/null; S6=$($V slot create f6); rc=$?
chk "create rc" $rc 0; chk "native path" "$(issnap $S6)" native; sleep 2; chk "status clean" "$(git -C $S6 status --porcelain | wc -l)" 0
$V slot remove f6 --drop >/dev/null 2>&1
echo "## 7. pool on ext4 (non-btrfs), seed present on btrfs: falls back"
E=/home/$USER/pfv-ext4; rm -rf $E; mkdir -p $E; df -T $E | tail -1
export VEPO_BTRFS_SEED_DIR=$SEEDS VEPO_SKELETON_DIR=$E/sk
$V new x7 >/dev/null; a=$EPOCHREALTIME; S7=$($V slot create x7 2>$OUT/x7.stderr); rc=$?; b=$EPOCHREALTIME
echo "  create_ms=$(ms $a $b) rc=$rc path=$S7 $(head -c 300 $OUT/x7.stderr)"
chk "create rc" $rc 0; chk "native path" "$(issnap $S7)" native; sleep 2
a=$EPOCHREALTIME; l=$(git -C $S7 status --porcelain | wc -l); b=$EPOCHREALTIME; echo "  first status ms=$(ms $a $b)"; chk "status clean" "$l" 0
$V slot remove x7 --drop >/dev/null 2>&1
echo "## 8. seed directory on ext4: seed build must refuse; create falls back"
export VEPO_BTRFS_SEED_DIR=$E/seeds VEPO_SKELETON_DIR=$H/sk
echo "  slot seed: $($V slot seed 2>&1 | tr '\n' ' ') rc=$?"
rm -rf $H; $V new y8 >/dev/null; S8=$($V slot create y8); rc=$?; chk "create rc" $rc 0; chk "native path" "$(issnap $S8)" native
$V slot remove y8 --drop >/dev/null 2>&1; rm -rf $E
echo "## 9. seed integrity at the end"
export VEPO_BTRFS_SEED_DIR=$SEEDS
chk "seed content, modes, sizes, mtimes and inodes unchanged" "$(seedsum)" "$SUM0"
chk "seed still read-only" "$(btrfs property get -ts $SEED ro 2>&1)" "ro=true"
echo DONE
