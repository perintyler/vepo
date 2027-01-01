#!/bin/bash
# usage: run.sh NAME [harness args...]   -> /work/cb/NAME (out), /work/cb/NAME.log ending in EXIT=
name=$1; shift
source ~/.cargo/env
mkdir -p /work/cb
cd /work/cb
{
  date -u
  python3 /work/cb/concurrent_build_bench.py --vepo /work/vepo-main/target/release/vepo \
    --fixture /work/fixtures/ripgrep --out /work/cb/$name --vepo-home /work/cb/vhome-$name \
    --sccache /work/tools/sccache-v0.21.0-x86_64-unknown-linux-musl/sccache "$@"
  code=$?
  date -u
  echo EXIT=$code
} > /work/cb/$name.log 2>&1
