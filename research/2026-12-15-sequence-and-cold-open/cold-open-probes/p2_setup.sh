#!/bin/bash
# Probe 2 setup: a btrfs subvolume holding a kernel worktree (unprivileged).
set -x
mkdir -p /work/p2
btrfs subvolume create /work/p2/base; echo "subvol create rc=$?"
cd /work/linux && git worktree add -q --detach /work/p2/base HEAD; echo "worktree rc=$?"
sleep 3
cd /work/p2/base && git status --porcelain | wc -l && git status --porcelain | wc -l
btrfs subvolume show /work/p2/base | head -3
