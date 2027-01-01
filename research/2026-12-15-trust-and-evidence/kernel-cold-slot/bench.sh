#!/bin/bash
# usage: bench.sh <mode> <run>   mode: vepo|sparse|full  (tuned via env TUNED=1 label)
set -u
B=~/work/coldslot.noindex
H=$B/linux-src
V=$B/vepo-src/target/release/vepo
mode=$1; run=$2; tag=${TAG:-default}
OUT=$B/results; mkdir -p $OUT
log=$OUT/$mode-$tag-$run.log
now(){ perl -MTime::HiRes=time -e 'printf "%.3f\n", time'; }
el(){ perl -e "printf '%.2f', $2-$1"; }
{
echo "== $mode $tag run $run $(date)"
uptime
ps -Ao pcpu,pid,comm -r | head -6
} > $log
cd $H
case $mode in
vepo)
  export VEPO_SKELETON_DIR=$B/pools/$tag-$run VEPO_SLOT_TRACE=1
  t0=$(now); P=$($V slot create cold-$tag-$run 2>>$log); t1=$(now)
  echo "slot=$P" >> $log
  D=$P ;;
sparse)
  D=$B/wt/sparse-$tag-$run
  t0=$(now)
  git worktree add -q --detach --no-checkout $D HEAD 2>>$log
  git -C $D sparse-checkout set --cone kernel 2>>$log
  git -C $D checkout -q --detach HEAD 2>>$log || git -C $D reset -q --hard 2>>$log
  t1=$(now) ;;
full)
  D=$B/wt/full-$tag-$run
  t0=$(now); git worktree add -q --detach $D HEAD 2>>$log; t1=$(now) ;;
esac
cd $D
t2=$(now); git status --porcelain > $OUT/$mode-$tag-$run.st1 2>&1; t3=$(now)
git status --porcelain > $OUT/$mode-$tag-$run.st2 2>&1; t4=$(now)
echo "files_in_dir=$(git ls-files -t | grep -vc '^S')  status_lines=$(wc -l < $OUT/$mode-$tag-$run.st1)" >> $log
echo "RESULT $mode $tag $run create=$(el $t0 $t1) status1=$(el $t2 $t3) status2=$(el $t3 $t4)" | tee -a $log
