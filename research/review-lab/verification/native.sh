#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
out="$(realpath "$2")"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
git -C "$1" archive d4249efee820f684c1bb0dd5ee65509628da41e5 | tar xf - -C "$tmp"
git -C "$tmp" apply --no-index "$PWD/fixtures/narrow.patch"
env CARGO_INCREMENTAL=0 CARGO_PROFILE_DEV_DEBUG=0 CARGO_BUILD_JOBS=4 CARGO_TARGET_DIR="$tmp/target" cargo build --manifest-path "$tmp/Cargo.toml" --offline --locked -p vepo-cli --bin vepo
python3 -IB fixtures/native.py "$tmp/target/debug/vepo" "$out/native"
