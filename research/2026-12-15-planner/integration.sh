#!/bin/bash
set -euo pipefail
date -u
source "$HOME/.cargo/env"
cd "$HOME/src"
export CARGO_BUILD_JOBS=7 CARGO_PROFILE_TEST_DEBUG=0 CARGO_PROFILE_DEV_DEBUG=0 RUST_TEST_THREADS=3
tar -xzf ../latest.tgz
sha256sum -c ../latest.sha256
cargo fmt --all -- --check
cargo test --locked -p vepo-cli --bin vepo -- linux_watcher
cargo test --locked -p vepo-project --lib reconcile
cargo test --locked -p vepo-cli --test lifecycle_chaos
cargo clippy --locked -p vepo-cli -p vepo-project --all-targets -- -D warnings
date -u
