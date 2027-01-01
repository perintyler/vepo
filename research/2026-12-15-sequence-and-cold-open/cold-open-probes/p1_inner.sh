#!/bin/bash
# Runs INSIDE the user+mount namespace. Args: sample-dir seed-dir out-file [hold]
set -u
S=$1; SEED=$2; OUT=$3; HOLD=${4:-0}
M=$S/mnt
ms() { echo "$1 $2" | awk '{printf "%.2f", ($2-$1)*1000}'; }
t() { # name cmd...
  local n=$1; shift
  local a=$EPOCHREALTIME
  "$@" >/dev/null 2>$S/err.$n; local rc=$?
  local b=$EPOCHREALTIME
  echo "$n $(ms $a $b) rc=$rc" >> $OUT
}
echo "id $(id -u):$(id -g)" >> $OUT
t mount mount -t overlay overlay -o lowerdir=$SEED,upperdir=$S/upper,workdir=$S/work $M
grep " $M " /proc/self/mounts >> $OUT
cd $M || exit 1
export GIT_OPTIONAL_LOCKS=1
# first git status, with read-bytes accounting (rchar includes reaped children)
r0=$(awk '/^rchar/{print $2}' /proc/$$/io)
t git_status_first git status --porcelain
r1=$(awk '/^rchar/{print $2}' /proc/$$/io)
echo "git_status_first_rchar $((r1-r0))" >> $OUT
echo "git_status_first_lines $(git status --porcelain | wc -l)" >> $OUT
r0=$(awk '/^rchar/{print $2}' /proc/$$/io)
t git_status_repeat git status --porcelain
r1=$(awk '/^rchar/{print $2}' /proc/$$/io)
echo "git_status_repeat_rchar $((r1-r0))" >> $OUT
t git_status_repeat2 git status --porcelain
t rg_lib rg -c EXPORT_SYMBOL lib/
echo "rg_lib_matches $(rg -c EXPORT_SYMBOL lib/ | wc -l)" >> $OUT
t gcc_crc gcc -O2 -o gen_crc64table lib/crc/gen_crc64table.c
t run_crc ./gen_crc64table
echo "run_crc_bytes $(./gen_crc64table | wc -c)" >> $OUT
t write_file bash -c 'echo hello > lib/vepo_probe_new.txt; echo "// edit" >> lib/crc/crc32-main.c'
echo "upper_files $(cd $S/upper && find . -type f | sort | tr '\n' ' ')" >> $OUT
echo "seed_has_new $(ls $SEED/lib/vepo_probe_new.txt 2>&1 | head -1)" >> $OUT
echo "seed_crc32_tail $(tail -1 $SEED/lib/crc/crc32-main.c | head -c 40)" >> $OUT
t git_status_after_write git status --porcelain
echo "git_status_after_write_out $(git status --porcelain | tr '\n' ';')" >> $OUT
if [ "$HOLD" = 1 ]; then
  echo $$ > $S/holder.pid
  exec sleep 900
fi
