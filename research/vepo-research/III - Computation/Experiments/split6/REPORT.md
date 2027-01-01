# Which discarded work is optional?

In five ordered Vepo revisions, one saved-file content digest replaced twelve. Four failed targets retained their exact errors. One target still needed two grammar-specific parses of the same bytes. After repair the batch required three content digests. Independent and optimized reports matched byte for byte before and after repair. All 25 Git acquisitions were still performed each time.

Private child vfr-1219-computation-split6 9e5f871e9080bbb3145180dc1c81edb4c12f07603eefab921f212293927e6c5d from 032e5858cd0d32d2ecaa2ce7960c9af6838d1e6a981d3d853c7404983cb66a53 on Git base d6036f206787580a4b0f6d8548b43e1579589ecf. Manifest evidence.sha has SHA-256 1feea5f38633e55ae861c5e8f85ceef680b55a5740d34412895b50ba0731d73e.

## Separation and proof

For a fixed ordered multi-target syntax request, let D be the number of distinct byte strings across all regular files in completely **bound** saved targets. Include targets that later fail parsing. Exclude drafts. The policy requires a correct FrozenText at each of these positions before existing batch parsing. An initially unknown deterministic content-digest oracle must be consulted at least D times, since changing its value at an unqueried string could change a required snapshot. This conditional bound concerns API calls with no external digest witnesses. It implies no computational hardness for BLAKE3, no lower bound on bytes hashed by arbitrary implementations and no D lower bound for final outcomes alone. The implementation attains D.

The previous D+F bound counted fresh validations at fixed ordinals, including abandoned misses. Two changes matter.

1. A saved flat document already owns a full, initialized, immutable block. Its constructor rejects NUL before decoding UTF-8. We still apply the size test after construction. With adequate resources, freeze now has no reachable ordinary error for this representation. The full extent exists and is NUL-free. A digest is required only once the final path has bound. In contrast, a draft extent that fails to load can be the first error ahead of a missing later path. Drafts retain immediate freezing.
2. Byte validation and digest generation depend only on the bytes here. Use one compressed trie per length across ordinal, grammar and mode. Exact equality permits an earlier validated pending block to witness another path of the same target. Reuse operates only after independent acquisition and projection. Path and grammar selection remain per occurrence. Restore the freshly acquired executable flag on each clone. Allocate fresh parse handles until the existing grammar-aware, byte-checked coalescing stage. Keep the current Delta, draft token and diagnostic order.

A miss inserts a reference into an exclusive transaction. Later paths see earlier validated pending blocks. Every overwritten link records its immediate predecessor. Reverse replay on failure restores even repeated writes to the same link, then truncation removes appended nodes and texts. On success freeze each new distinct valid string once in insertion order and clear the journal. Induction over completed bindings gives exactly one published slot per distinct byte string. No failed binding publishes anything. No digest is computed for a failed saved binding. The implementation retains ordinary error propagation on freeze as a precaution.

The strategy specializes demand-driven computation, as formalized with thunks and observers in [Hammer et al., Adapton](https://matthewhammer.org/adapton/adapton-pldi2014.pdf), and compressed radix indexing from [Leis et al., section III](https://db.in.tum.de/~leis/papers/ART.pdf). The specific result here is the separation of ordered fallible validation from deferred total work at a verified Vepo representation boundary. No general novelty claim.

## What the counts charge

| Input | Independent / shared document digests | Bytes passed to digest | Fresh / sample probes | Batch parses |
|---|---:|---:|---:|---:|
| Five targets with corrupt object | 12 / 1 | 136 / 10 | 78 / 78 | 2 |
| Same targets after repair | 13 / 3 | 152 / 38 | 102 / 102 | 5 |
| Disjoint | 8 / 8 | 80 / 80 | 34 / 24 | 8 |
| Overlap | 8 / 2 | 80 / 20 | 64 / 58 | 2 |
| Duplicate path and missing ID | 12 / 4 | 136 / 46 | 90 / 90 | 4 |
| Two languages and overlay | 12 / 4 | 128 / 46 | 82 / 82 | 5 |
| Missing later path | 4 / 0 | 40 / 0 | 0 / 0 | 0 |
| Alternating long files | 4 / 2 | 16384 / 8192 | 12288 / 12286 | 2 |

The harness counts successful returns from freeze. Each return executes exactly one digest finalization in the pinned implementation. Counters exclude other uses of hashing. For the five-target tape, ordered paths are a.rs, b.py, a.rs, c.rs. The first four revisions encounter absence, substitution of a Git object, NUL and invalid UTF-8 respectively. The invalid UTF-8 case uses a missing later file in place of the reviewer's proposed link. The fifth has identical content at all four positions, with an executable Python file. Only that grammar reports a syntax error. The Git reader independently reduced full typed Git hashes from 25 to 15, paying ten comparisons over 114 bytes and copying 1,565 witness bytes before repair. Parser counts were unchanged between the two arms on this tape.

Each trie query consumes at most L fresh probes on L bytes. Routing reads an edge label instead of another sample byte. No additional full source buffer is copied into this index. Pooled snapshots still allocate descriptors and share the immutable payload. With D published classes, M pending distinct misses and K occupied length roots, nodes and links each number at most 2(D+M)−K, journal entries at most 3M. This counts occupied entries. A second independent reviewer showed that one long failed prefix leaves backing capacity even when D is zero. Allocated capacity can reflect the maximum failed target as well as successes. Acquisition, UTF-8 checks, descriptor cloning, hashing inside maps, temporary paths and memory pressure may dominate. Disjoint input saves no digest calls. No elapsed-time claim.

## Replay and limits

Use shasum -a 256 -c evidence.sha in this directory. Run bash /path/to/split6/replay-module.sh in a Vepo workspace for the unmodified index with substitute types using Rust 1.93.1. Of 13,122 traces, 1,572 succeeded, 3,510 each returned absence, NUL and UTF-8 errors, and 1,020 took the deliberately injected second-finalization failure. That artificial fault checks rollback beyond the production contract. Two fresh Sol reviews cover the validation boundary and transaction separately.

In the saved child run the following.

    cargo test --offline --locked --lib -p vepo-project syntax:: -- --nocapture
    cargo test --offline --locked --lib -p vepo-direct source::objects -- --nocapture
    cargo clippy --offline --locked --lib --tests -p vepo-project --no-deps
    vepo check 9e5f871e9080bbb3145180dc1c81edb4c12f07603eefab921f212293927e6c5d

The authorized Mac verified 111 source checksums on Rust 1.100.1. The first three commands passed, 20 and 3 tests, 282 and 35 filtered. Clippy reported a workspace authors manifest advisory. Cleanup was verified. Local formatting passed. The local configured gate is scheduled separately. The singleton path, different external observations, changed representations and lazy draft block fault injection are outside the optimized guarantee. Existing stale and valid draft tests passed.

A next decision is whether the live metadata high-water cost justifies a transactional overlay with independently releasable allocations. Another is the exact worst-case price of bounded witness eviction when live source storage is unavailable.
