#!/bin/bash
set -eux
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y git build-essential pkg-config libssl-dev btrfs-progs ripgrep python3 curl fuse3 tmux
DEV=/dev/disk/by-id/google-local-nvme-ssd-0
if ! mountpoint -q /work; then
  blkid "$DEV" | grep -q btrfs || mkfs.btrfs -f "$DEV"
  mkdir -p /work
  mount -o noatime "$DEV" /work
  chmod 1777 /work
fi
touch /var/tmp/startup-done
