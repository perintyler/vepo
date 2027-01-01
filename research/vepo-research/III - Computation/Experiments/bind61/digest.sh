#!/bin/bash
set -eu
reg=("$HOME"/.cargo/registry/src/*/blake3-1.8.9/c)
test "${#reg[@]}" = 1
cd "$reg"
shasum -a 256 blake3{.h,_impl.h,.c,_dispatch.c,_portable.c}
cc -dynamiclib -O0 -DBLAKE3_USE_NEON=0 -DBLAKE3_NO_SSE2 -DBLAKE3_NO_SSE41 -DBLAKE3_NO_AVX2 -DBLAKE3_NO_AVX512 blake3.c blake3_dispatch.c blake3_portable.c -o "$1"
