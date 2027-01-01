#!/bin/bash
set -eu
core=("$HOME"/.cargo/registry/src/*/tree-sitter-0.25.10)
go=("$HOME"/.cargo/registry/src/*/tree-sitter-go-0.23.4)
test "${#go[@]}" = 1 && test "${#core[@]}" = 1 || exit 1
cc --version
python3.13 --version
(cd "$core" && find src include -type f |LC_ALL=C sort |xargs shasum -a 256 |shasum -a 256)
(cd "$go" && find src -type f |LC_ALL=C sort |xargs shasum -a 256 |shasum -a 256)
cc -O0 -std=gnu11 -I "$go/src" -I "$core/include" -I "$core/src" "$core/src/lib.c" "$go/src/parser.c" "$(dirname "$0")/probe.c" -o "$1"
