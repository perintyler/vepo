#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
d="$1"
t="$d/tree-sitter-0.25.10"
r="$d/tree-sitter-rust-0.23.3"
cc -O0 -I"$t/include" -I"$t/src" -I"$r/src" "$E/reader.c" "$t/src/lib.c" "$r/src/parser.c" "$r/src/scanner.c" -o "$d/reader"
