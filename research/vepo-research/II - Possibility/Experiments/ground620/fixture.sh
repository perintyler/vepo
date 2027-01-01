#!/bin/bash
set -euo pipefail
U="$(mktemp -d "$TMPDIR/cache620.XXXXXX")"
for k in old new; do
    mkdir -p "$U/$k/src"
    printf '[package]\nname="reader620fixture"\nversion="0.0.0"\nedition="2021"\n' > "$U/$k/Cargo.toml"
    printf 'fn main(){println!("%s")}\n' "$k" > "$U/$k/src/main.rs"
done
for b in shared separate; do
    for k in new old; do
        i="$b"
        if test "$b" = separate; then i="$b-$k"; fi
        out="$U/out-$b-$k"
        CARGO_BUILD_BUILD_DIR="$U/cache-$i" cargo build -q --manifest-path "$U/$k/Cargo.toml" --offline -j1 --target-dir "$out"
        result="$("$out/debug/reader620fixture")"
        echo "$b $k $result"
        if test "$b" = separate; then test "$result" = "$k"; fi
    done
done
