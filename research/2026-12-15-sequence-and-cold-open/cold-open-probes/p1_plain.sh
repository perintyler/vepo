#!/bin/bash
# Probe 1 baseline: same operations on the plain seed checkout (a git worktree of /work/linux).
# Usage: p1_plain.sh <nsamples>. Leaves the seed unmodified (build output goes to /work/p1/plain).
set -u
N=${1:-6}; SEED=/work/seed; P=/work/p1/plain
ms() { echo "$1 $2" | awk '{printf "%.2f", ($2-$1)*1000}'; }
rm -rf $P; mkdir -p $P
cd $SEED
for i in $(seq 1 $N); do
  OUT=$P/s$i.out; : > $OUT
  t() { local n=$1; shift; local a=$EPOCHREALTIME; "$@" >/dev/null 2>&1; local rc=$?; local b=$EPOCHREALTIME; echo "$n $(ms $a $b) rc=$rc" >> $OUT; }
  r0=$(awk '/^rchar/{print $2}' /proc/$$/io)
  t git_status git status --porcelain
  r1=$(awk '/^rchar/{print $2}' /proc/$$/io)
  echo "git_status_rchar $((r1-r0))" >> $OUT
  t rg_lib rg -c EXPORT_SYMBOL lib/
  t gcc_crc gcc -O2 -o $P/gen_crc64table lib/crc/gen_crc64table.c
  t run_crc $P/gen_crc64table
  t write_file bash -c "echo hello > $P/new.txt; echo '// edit' >> $P/crc32-main.c"
done
echo DONE
