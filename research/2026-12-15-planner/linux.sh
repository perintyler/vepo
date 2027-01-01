#!/bin/bash
set -euo pipefail
date -u
if [ "$1" = bootstrap ]; then
  sudo apt-get -qq update
  sudo DEBIAN_FRONTEND=noninteractive apt-get -qq install -y build-essential curl git pkg-config libssl-dev ripgrep nodejs btrfs-progs > ~/apt.log
  curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y --profile minimal --component rustfmt --component clippy --no-modify-path
  git config --global user.name Test
  git config --global user.email test@example.invalid
  mkdir -p src
  tar -xzf base-linux.tar.gz -C src
fi
cd src
tar -xzf ../edit.tgz
sha256sum -c ../manifest.sha256
source "$HOME/.cargo/env"
export CARGO_BUILD_JOBS=7 CARGO_PROFILE_TEST_DEBUG=0 CARGO_PROFILE_DEV_DEBUG=0 RUST_TEST_THREADS=3
rustc --version
git --version
node --version
findmnt -no FSTYPE /
if [ "$1" = bootstrap ] || [ "$1" = focused ]; then
  cargo fmt --all -- --check
  cargo test --locked -p vepo-cli --bin vepo -- linux_watcher
  cargo test --locked -p vepo-project --lib reconcile
  cargo test --locked -p vepo-cli --test lifecycle_chaos -- slot_transition
else
  cargo test --locked -p vepo-project -p vepo-cli -p vepo-mcp --no-fail-fast
fi
date -u
