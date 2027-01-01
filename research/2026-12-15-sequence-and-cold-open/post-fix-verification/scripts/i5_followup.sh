#!/bin/bash
# Item 5 follow-ups: compare snapshot Slot against a native Slot for the same Delta; leftover in a reused snapshot Slot; dependency-bearing repo.
set -u
V=$1; W=/work/pfv/i5; REPO=$W/linux; SEEDS=$W/seeds
export VEPO_NO_SHIM=1 VEPO_LAZY_SLOT=0 VEPO_SLOT_PREWARM=0
envs() { H=$W/state-$1; export VEPO_SKELETON_DIR=$H/sk VEPO_CACHE_DIR=$H/cache VEPO_INDEX_DIR=$H/index VEPO_DEP_CACHE_DIR=$H/deps; }
cd $REPO
echo "## a. same Delta (e1: edit, delete, add, chmod, plus later slot writes) in a native Slot and in a snapshot Slot"
envs fnat; rm -rf $H; unset VEPO_BTRFS_SNAPSHOT VEPO_BTRFS_SEED_DIR; SN=$($V slot create e1); sleep 2; git -C $SN status --porcelain -uall | sort > /tmp/st_native.txt; $V slot remove e1 >/dev/null 2>&1
envs fsnap; rm -rf $H; export VEPO_BTRFS_SNAPSHOT=1 VEPO_BTRFS_SEED_DIR=$SEEDS; SS=$($V slot create e1); git -C $SS status --porcelain -uall | sort > /tmp/st_snap.txt
echo "native status: $(tr '\n' ';' < /tmp/st_native.txt)"; echo "snap   status: $(tr '\n' ';' < /tmp/st_snap.txt)"; echo "snapshot marker: $(ls $SS/.vepo-slot-btrfs 2>&1)"
cmp -s /tmp/st_native.txt /tmp/st_snap.txt && echo "PASS identical git status" || echo "FAIL status differs"
echo "tree diff native vs snapshot (content): $(diff -rq --no-dereference -x .git -x '.vepo-*' $SN $SS 2>&1 | head -5 | tr '\n' ';') lines=$(diff -rq --no-dereference -x .git -x '.vepo-*' $SN $SS 2>&1 | wc -l)"
echo "mode/type listing diff native vs snapshot: $(diff <(cd $SN && find . -path ./.git -prune -o -not -name '.vepo-*' -printf '%p %y %m\n' | sort) <(cd $SS && find . -path ./.git -prune -o -not -name '.vepo-*' -printf '%p %y %m\n' | sort) | head -8 | tr '\n' ';')"
echo "ls-files -s equal: $([ "$(git -C $SN ls-files -s | sha1sum)" = "$(git -C $SS ls-files -s | sha1sum)" ] && echo yes || echo NO)"
echo "## b. release, reuse the snapshot Slot for a clean Delta, compare with host"
$V slot remove e1 >/dev/null 2>&1; $V new clean$$ >/dev/null; S3=$($V slot create clean$$); echo "reused: $S3 marker=$(ls $S3/.vepo-slot-btrfs 2>&1)"
echo "status: [$(git -C $S3 status --porcelain -uall | tr '\n' ';')]"
echo "diff vs host: $(diff -rq --no-dereference -x .git -x .vepo -x '.vepo-*' $REPO $S3 2>&1 | tr '\n' ';')"
echo "mode diff vs host: $(diff <(cd $REPO && find . -path ./.git -prune -o -path ./.vepo -prune -o -not -name '.vepo-*' -printf '%p %y\n' | sort) <(cd $S3 && find . -path ./.git -prune -o -not -name '.vepo-*' -printf '%p %y\n' | sort) | head -5 | tr '\n' ';')"
echo "exec bit on scripts/Makefile.lib in reused slot: $(stat -c %a $S3/scripts/Makefile.lib) (host $(stat -c %a $REPO/scripts/Makefile.lib)); git diff: [$(git -C $S3 diff --stat | tail -1)]"
$V slot remove clean$$ --drop >/dev/null 2>&1
echo "## c. dependency-bearing project (ripgrep, has Cargo.toml) with the feature on"
R=/work/pfv/i5/rg; rm -rf $R; cp -a /work/pfv/i3/ripgrep $R; cd $R; $V init >/dev/null 2>&1
envs frg; rm -rf $H; export VEPO_BTRFS_SEED_DIR=$W/seeds-rg
echo "slot seed: $($V slot seed 2>&1 | tr '\n' ' ')"
$V new d >/dev/null; S=$($V slot create d); echo "create rc=$? marker=$([ -f $S/.vepo-slot-btrfs ] && echo SNAPSHOT || echo native) inode=$(stat -c %i $S) status_lines=$(git -C $S status --porcelain | wc -l)"
$V slot remove d --drop >/dev/null 2>&1
echo DONE
