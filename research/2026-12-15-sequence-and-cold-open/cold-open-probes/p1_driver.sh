#!/bin/bash
# Probe 1: seed overlay. Usage: p1_driver.sh <variant: root|ident> <nsamples>
set -u
VAR=$1; N=${2:-6}
REPO=/work/linux; SEED=/work/seed; P=/work/p1/$VAR; HERE=$(cd $(dirname $0) && pwd)
ms() { echo "$1 $2" | awk '{printf "%.2f", ($2-$1)*1000}'; }
rm -rf $P 2>/dev/null; mkdir -p $P
COMMIT=$(git -C $REPO rev-parse HEAD)
case $VAR in
  root)  US="unshare -Urm" ;;
  ident) US="unshare -Um --map-user=$(id -u) --map-group=$(id -g) --keep-caps" ;;
esac
for i in $(seq 1 $N); do
  S=$P/s$i; OUT=$P/s$i.out
  a=$EPOCHREALTIME
  mkdir -p $S/upper $S/work $S/mnt
  A=$REPO/.git/worktrees/p1-$VAR-$i
  rm -rf $A; mkdir -p $A
  echo $COMMIT > $A/HEAD; echo ../.. > $A/commondir; echo $S/mnt/.git > $A/gitdir; echo probe > $A/locked
  cp --reflink=always -p $REPO/.git/worktrees/seed/index $A/index
  echo "gitdir: $A" > $S/upper/.git
  b=$EPOCHREALTIME
  echo "prep $(ms $a $b)" > $OUT
  a=$EPOCHREALTIME
  $US bash $HERE/p1_inner.sh $S $SEED $OUT 0
  b=$EPOCHREALTIME
  echo "whole_unshare_session $(ms $a $b)" >> $OUT
  # separately: cost of just entering the namespace and mounting (fresh dirs)
  mkdir -p $S/u2 $S/w2 $S/m2
  a=$EPOCHREALTIME
  $US mount -t overlay overlay -o lowerdir=$SEED,upperdir=$S/u2,workdir=$S/w2 $S/m2
  b=$EPOCHREALTIME
  echo "unshare_plus_mount_process $(ms $a $b)" >> $OUT
done
echo DONE
