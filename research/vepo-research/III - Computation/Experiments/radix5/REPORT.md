# Interleaved versions in Vepo

Child 032e5858cd0d32d2ecaa2ce7960c9af6838d1e6a981d3d853c7404983cb66a53 from 6a3c5081fcfa93e34f9252d47fd4936c0572af87f32ede47204318f5ec9e6f2b on d6036f206787580a4b0f6d8548b43e1579589ecf. The prior policy kept only the latest successfully bound saved input. Here alternating two 4,096-byte versions required two freezes in four requests, 12,288 fresh comparison probes and two existing batch parser calls. All eight Git acquisitions remained, with two Git object hashes and six exact comparisons.

## Bound

In one ordered multi-target request, partition by path ordinal and length. Each ordinal fixes the grammar. Let D count distinct (ordinal, bytes) keys in completely bound saved targets. Let F count reached files of abandoned targets without an earlier completed witness, including delivered invalid data. Acquisitions that return no bytes contribute no key. Under a positive policy authorizing only completed live inputs, every first completion and each abandoned miss must reach fresh validation. All other reached keys have a live immutable representative. This attains D+F fresh validations under that contract. Rejections can precede freeze.

Each node checks a compressed prefix against a resident sample. The next routing byte proves equality at its position. Every step consumes a fresh offset or exits. On hits all L positions are necessary to identify an unrestricted fresh L-byte string absent a trusted equality proof. Misses may cost L probes before fallback. A missing link adds a leaf. A mismatch splits the compressed range into two children. With K nonempty partitions every internal node has at least two children, giving at most 2D−K nodes and as many links. The index copies no additional complete text buffers. References, edge bytes, allocation, pending plans and retained operand reads cost extra. The bound excludes acquisition, fallback validation, map internals and parsing.

There is one visit per ordinal even for duplicate paths. Staged plans affect disjoint roots. Admit only on successful binding. Keep every independent leaf lookup and drop plans on error. Clone validated text with the current mode and fresh parse state, keeping drafts out. This relies on flat single-block saved files, fixed recipes, adequate resources and coupled external observations. The index specializes path compression and lazy expansion in [Leis, Kemper and Neumann, section III](https://db.in.tum.de/~leis/papers/ART.pdf). The verification result concerns the conditional work bound and authorized admission into already live inputs.

| Case | Separate freezes | Indexed freezes | Fresh probes | Batch parses |
|---|---:|---:|---:|---:|
| Disjoint | 8 | 8 | 30 | 8 |
| Overlap | 8 | 2 | 60 | 2 |
| Duplicate path with absent ID | 12 | 7 | 54 | 4 |
| Two languages and overlay | 12 | 5 | 72 | 5 |
| Missing later path | 4 | 4 | 0 | 0 |
| Alternating | 4 | 2 | 12288 | 2 |
| Long split variants | 8 | 4 | 24577 | 4 |
| Mode, invalid text and repair | 5 | 2 | 49 | 2 |

Full serialized singleton outcomes matched. The last case previously used three freezes. Disjoint inputs paid 20 hashes plus extra indexing. No speedup or total resource savings inferred.

A fresh Sol review identified a warm rollback gap. Supplementary standalone replay runs the saved index with substitute binder types. Nine searches including rejected splits cost 26 probes and left four leaves in six nodes. Three sweeps of all 2,048 binary strings of length 11 with every third first-sweep insertion rejected cost 64,667 probes across 6,144 requests and ended with 4,095 nodes. These larger checks extend the native plan after review. Native binder tests include empty-tree aborts and overlaid base loss. Offset monotonicity follows by inspection.

## Replay

SHA-256 of evidence.sha is ee34a4e762e261dec94ff8a32ac06d2c458a8a7a172bd9afd19aa7d611cee4c3. Run shasum -a 256 -c evidence.sha here. Use bash /path/to/radix5/replay-module.sh from a Vepo workspace with Rust 1.93.1. From the saved child use the following commands.

    cargo test --offline --locked --lib -p vepo-project syntax:: -- --nocapture
    cargo test --offline --locked --lib -p vepo-direct source::objects -- --nocapture
    cargo clippy --offline --locked --lib --tests -p vepo-project --no-deps
    vepo check 032e5858cd0d32d2ecaa2ce7960c9af6838d1e6a981d3d853c7404983cb66a53

The first three ran on the authorized Rust 1.100.1 Mac. All 111 source hashes verified. Tests passed 18 and 3 with 282 and 35 filtered. Clippy succeeded with an existing workspace authors manifest warning. Remote scratch verified absent. Local formatting and configured dry selection succeeded. Actual local gate pending separately.

Four freezes were spent on missing-later-path targets with zero available results. Can the fallible steps of validation be separated from digest creation so only complete targets incur the latter cost?
