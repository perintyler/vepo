#!/bin/bash
set -eu
export LC_ALL=C
shasum -a 256 "$1"
symbol=$(nm -n "$1" | grep -E ' t __RNvX.*3CmdNtNt.*19augment_subcommands$')
echo "$symbol"
otool -arch arm64 -tv "$1" | awk -v addr="${symbol%% *}" '$1==addr{n=16} n>0{print;n--;if(!n)exit}'
