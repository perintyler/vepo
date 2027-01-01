#!/bin/bash
# Item 5 timing: cold `vepo slot create` + first `git status` on the kernel: btrfs-snapshot Slot vs default cold Slot vs tuned sparse worktree.
# Usage: i5_bench.sh <vepo> <n>
set -u
V=$1; N=${2:-7}
W=/work/pfv/i5; REPO=$W/linux; GITSIDE=$W/linux-git; SEEDS=$W/seeds; OUT=$W/out
ms() { echo "$1 $2" | awk '{printf "%.2f", ($2-$1)*1000}'; }
export VEPO_NO_SHIM=1 VEPO_LAZY_SLOT=0 VEPO_SLOT_TRACE=1
envfor() { # snap|def
  H=$W/state-$1
  export VEPO_SKELETON_DIR=$H/sk VEPO_CACHE_DIR=$H/cache VEPO_INDEX_DIR=$H/index VEPO_DEP_CACHE_DIR=$H/deps
  if [ $1 = snap ]; then export VEPO_BTRFS_SNAPSHOT=1 VEPO_BTRFS_SEED_DIR=$SEEDS; else unset VEPO_BTRFS_SNAPSHOT VEPO_BTRFS_SEED_DIR; fi
}
wait_gone() { for _ in $(seq 1 300); do pgrep -f "[l]ease start $1 " >/dev/null || return 0; sleep 0.1; done; echo "WARN daemon for $1 still alive"; }
if [ ! -d $REPO ]; then
  mkdir -p $W $OUT
  for d in $REPO $GITSIDE; do cp -a --reflink=always /work/linux $d; rm -rf $d/.git/worktrees $d/.vepo; git -C $d worktree prune; done
  sleep 2
  echo "host status lines: $(git -C $REPO status --porcelain | wc -l) / $(git -C $GITSIDE status --porcelain | wc -l)"
  cd $REPO; $V init > $OUT/init.log 2>&1; echo "init rc=$?"
fi
cd $REPO; $V --version
envfor snap
if [ ! -d $SEEDS ]; then
  sync; sleep 1; U0=$(df -B1 --output=used /work | tail -1)
  a=$EPOCHREALTIME; $V slot seed --json > $OUT/seed.json 2> $OUT/seed.stderr; rc=$?; b=$EPOCHREALTIME
  sync; sleep 2; U1=$(df -B1 --output=used /work | tail -1)
  echo "seed_build wall_ms=$(ms $a $b) rc=$rc df_used_delta_mb=$(( (U1-U0)/1048576 ))" | tee -a $OUT/seed.txt
  cat $OUT/seed.json $OUT/seed.stderr
  a=$EPOCHREALTIME; $V slot seed --json > $OUT/seed2.json 2>&1; b=$EPOCHREALTIME; echo "seed_rebuild_reuse wall_ms=$(ms $a $b)" | tee -a $OUT/seed.txt
fi
SEED=$(ls -d $SEEDS/*/ | head -1); SEED=${SEED%/}
echo "seed=$SEED du=$(du -sh $SEED | cut -f1) ro=$(btrfs property get -ts $SEED ro 2>&1) files=$(find $SEED -type f | wc -l)"
seedsum() { (cd $SEED && find . -type f -print0 | sort -z | xargs -0 -P1 sha1sum | sha1sum | cut -c1-40; find . -printf '%p %m %s %T@ %i\n' | sort | sha1sum | cut -c1-40) | tr '\n' ' '; }
echo "seedsum_before $(seedsum)" | tee $OUT/seedsum.txt
for i in $(seq 1 $N); do
  for M in snap def sparse; do
    sync; sleep 1
    if [ $M = sparse ]; then
      T="-c feature.manyFiles=true -c index.skipHash=true"; WT=$W/wt-$i
      a=$EPOCHREALTIME
      git -C $GITSIDE $T worktree add -q --detach --no-checkout $WT HEAD && git -C $WT $T sparse-checkout set --cone --sparse-index lib && git -C $WT $T checkout -q; rc=$?
      b=$EPOCHREALTIME
      lines=$(git -C $WT status --porcelain | wc -l)
      c=$EPOCHREALTIME
      echo "sparse$i create_ms=$(ms $a $b) status_ms=$(ms $b $c) total_ms=$(ms $a $c) rc=$rc status_lines=$lines files=$(find $WT -type f | wc -l)" | tee -a $OUT/timing.txt
      a=$EPOCHREALTIME; git -C $GITSIDE worktree remove --force $WT; b=$EPOCHREALTIME
      echo "sparse_rm$i remove_ms=$(ms $a $b)" | tee -a $OUT/timing.txt
      continue
    fi
    envfor $M
    a=$EPOCHREALTIME; rm -rf $H; b=$EPOCHREALTIME
    [ $i -gt 1 ] && echo "${M}_wipe$i wipe_pool_ms=$(ms $a $b)" | tee -a $OUT/timing.txt
    sync; sleep 1
    $V new $M$i > /dev/null 2>&1
    a=$EPOCHREALTIME
    S=$($V slot create $M$i 2>$OUT/$M$i.client.stderr); rc=$?
    b=$EPOCHREALTIME
    st=$(git -C $S status --porcelain); 
    c=$EPOCHREALTIME
    lines=$(printf '%s' "$st" | grep -c .)
    marker=$([ -f $S/.vepo-slot-btrfs ] && echo 1 || echo 0)
    echo "$M$i create_ms=$(ms $a $b) status_ms=$(ms $b $c) total_ms=$(ms $a $c) rc=$rc status_lines=$lines btrfs_marker=$marker head_ok=$([ "$(git -C $S rev-parse HEAD)" = "$(git -C $REPO rev-parse HEAD)" ] && echo 1 || echo 0)" | tee -a $OUT/timing.txt
    a=$EPOCHREALTIME; l2=$(git -C $S status --porcelain | wc -l); b=$EPOCHREALTIME
    echo "${M}_status2_$i status2_ms=$(ms $a $b) lines=$l2" >> $OUT/timing.txt
    [ $i = 1 ] && echo "$M slot files=$(find $S -type f -not -path '*/.git/*' | wc -l) subvol=$(btrfs subvolume show $S >/dev/null 2>&1 && echo yes || echo no)"
    sleep 20
    cat .vepo/leases/*.stderr.log > $OUT/$M$i.lease.stderr 2>/dev/null
    PID=$(pgrep -f "[l]ease start $M$i " | head -1); [ -n "$PID" ] && echo "${M}_rss$i rss_kb=$(awk '/VmRSS/{print $2}' /proc/$PID/status)" >> $OUT/timing.txt
    a=$EPOCHREALTIME; $V slot remove $M$i > $OUT/remove.last 2>&1; rc=$?; b=$EPOCHREALTIME
    echo "${M}_release$i slot_remove_ms=$(ms $a $b) rc=$rc" | tee -a $OUT/timing.txt
    wait_gone $M$i; $V drop $M$i > /dev/null 2>&1
  done
done
envfor snap
# physical removal of a released snapshot Slot
S=$H/sk/linux/slot-0
if [ -d $S ]; then
  a=$EPOCHREALTIME; btrfs subvolume delete $S > $OUT/subvol-delete.txt 2>&1; rc=$?; b=$EPOCHREALTIME
  echo "snap_subvol_delete ms=$(ms $a $b) rc=$rc $(head -c 200 $OUT/subvol-delete.txt | tr '\n' ' ')" | tee -a $OUT/timing.txt
  a=$EPOCHREALTIME; $V gc --all --json > $OUT/gc.json 2>&1; rc=$?; b=$EPOCHREALTIME
  echo "snap_gc_all ms=$(ms $a $b) rc=$rc slot_still_exists=$([ -d $S ] && echo 1 || echo 0)" | tee -a $OUT/timing.txt
fi
echo "seedsum_after $(seedsum)" | tee -a $OUT/seedsum.txt
echo DONE
