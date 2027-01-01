#!/bin/bash
# Start a holder namespace (identity map) for the outside-visibility test. Arg: name
REPO=/work/linux; SEED=/work/seed; S=/work/p1/hold-$1; HERE=$(cd $(dirname $0) && pwd)
rm -rf $S; mkdir -p $S/upper $S/work $S/mnt
A=$REPO/.git/worktrees/p1-hold-$1; rm -rf $A; mkdir -p $A
git -C $REPO rev-parse HEAD > $A/HEAD; echo ../.. > $A/commondir; echo $S/mnt/.git > $A/gitdir; echo probe > $A/locked
cp --reflink=always -p $REPO/.git/worktrees/seed/index $A/index
echo "gitdir: $A" > $S/upper/.git
exec unshare -Um --map-user=$(id -u) --map-group=$(id -g) --keep-caps bash $HERE/p1_inner.sh $S $SEED $S.out 1
