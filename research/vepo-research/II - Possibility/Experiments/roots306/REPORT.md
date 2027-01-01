# Native traversal matches all 22 predicted file sets

Private c112babe388a81b276144b367e6e4fe63787fbd12d566dc2ee6ae711d7262f15. Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b to d6036f206787580a4b0f6d8548b43e1579589ecf, route304 visits.json SHA-256 0a173ef1796c04e963bd770a802f55d6d9e9d863f21713880a4d4369de87342c. Materialize only Rust source files under crates/*/src in isolated temporary directories. Invoke [rustfmt](https://github.com/rust-lang/rustfmt) c62df63e460313be5b330d02ee95735fb170f5e57f7211606bc145ce3c09f9a5 in edition 2021 with empty configuration, emit stdout, all seven conventional root paths together at each state.

Every invocation succeeded on the route, including both endpoints. All 2165 emitted file headings across 22 states matched the expected sets obtained by following visit_route.targets from the roots. No duplicated headings appeared. At step ten 31 of 116 files were detached. The old whole-source directory had 66 files and the new one 135, all attached at the endpoints. Total input including controls 74186885 bytes. Stdout contains temporary paths, so the byte counters in replay assume the same temporary directory prefix length.

Missing or malformed attached children failed. A malformed detached child was ignored. Sol's deliberately unresolved re-export passed with a syntactically valid nonempty child. Thus traversal corroborates the selected static graph on these states and supplies no binding or build guarantee. Next test whether a reachable use can depend on a provider in a detached file.

From Slot set E here and run bash "$E/replay.sh" with obligations11 cache. Stages executed separately. Evidence 2e8c7cd832966911b05a4e97b811d14df68e7a89c27193af227b26cd98102be5.
