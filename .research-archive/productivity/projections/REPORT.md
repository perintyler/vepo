# Predicting syntax evidence from author footprints

Six real author deltas on `cbf4767e8b8402f18a547b2fde29ab2224f0f315` generated 64 subset states. Their full repository path footprints were disjoint. Probing the seed and sole authors predicted every observed file outcome in 57 held-out compositions and the seven seed/single-author states. The inference session requested 22 file occurrences. A fresh audit session requested 704 occurrences and verified the prediction. Each session invoked the parser 20 times. This is evidence of avoidable acquisition and query work when estimating candidates from certified local inputs. A separate independently bound audit remains necessary for exact evidence about a composed revision.

The forecast and its input-only correction were saved before composed syntax outcomes at `49b9a2ff40759ad3dba0c7c64c04dc721b555c5760788290195db3f1f57cb43e` and its descendant beginning `4528091b242a`. The forecast counted ten source paths and assumed availability. Input preflight corrected that to nine existing Rust files and two Python additions. The forecast also predicted clean syntax. It was falsified by an inherited Tree-sitter diagnostic on `crates/vepo-mcp/src/shared.rs` in all 64 states.

## Projection

For each requested path `p`, assign the sole editing author `a(p)` from the input operation manifests. For subset `S`, select `source(p, S) = a(p)` when `a(p)` belongs to `S`, and the seed otherwise. Project the per-file outcome from that source. The documentation author is absent from the Rust/Python observer, while its Markdown operations remain part of each composition containing that author.

The scheme uses two distinct equalities. First, the composed view at `p` must equal the selected input's view at `p` on leaf kind, source bytes and executable mode. Singleton ownership suggests that equality here, with the common base, disjoint path/ancestor namespaces and absence of shared edited ancestry. The pilot checks selected footprints and cohorts before forecasting, then audits the equality on actual results. Second, a fixed Tree-sitter grammar and exact bytes determine the parse result. Path, executable mode, acquisition errors and exact revision identity are distinct occurrence data. Two absent Python leaves replicated the corresponding singleton acquisition errors in each subset without their owners.

For live evidence, pin full input and output IDs, pass composition and namespace validation, bind the actual leaf, and compare its full bytes and grammar against the cached parse input. Check its mode and failure metadata from the current occurrence. A standalone diagnostic for one unavailable file does not recreate a batch request: one unavailable source path makes that candidate's whole result unavailable. A production shortcut around source binding would need separate proof and invalidation rules. Same-path merges, rename or delete endpoints, path-prefix conflicts, ancestor changes and moved targets require their own checks. Compilation, behavior, imports, runtime authorization and validation for landing remain outside this observer.

## Functional counts

| Work | Input projection | Independent audit |
| --- | ---: | ---: |
| Vepo manifest `diff --stat` calls | 7 | 0 |
| Compositions | 0 | 57 |
| Individual `read --json` calls | 0 | 79 |
| Stream requests | 8 | 192 |
| Requested file occurrences | 22 | 704 |
| Returned available file diagnostics | 20 | 640 |
| Unavailable outcomes | 2 | 64 |
| Actual parser calls | 20 | 20 |
| Worker pools created | 0 | 0 |

The audit independently grouped the nine Rust paths and issued both Python singleton queries for every subset, without using the forecast to prune them. It compared complete diagnostics and exact error text. Each composition was pinned by resolving the output ID through a `read --json` round trip, which accounts for 57 reads. Twenty-two additional reads compared the full composition with the owners' source bytes and executable modes for all eleven paths. The inference projected 704 results from its source observations, so it still performed 704 lookups to emit this complete result set. Its per-path outcome catalog, without expansion, takes one seed and one owner observation per path. The JSON records the fixed-request control and both merge fixtures separately. The table summarizes the final successful replay. During development, two input preflights stopped before any syntax call. Three earlier runs reached the audit, one stopped at the optimistic clean assertion, one at the first fixture conflict, and one at evidence serialization. An extra input-diagnostic request and isolated Rust compiler invocation identified the inherited grammar error. No timing or resource improvement is estimated.

The two `shared.rs` digests both report line 16, byte column 1, `unexpected syntax`, on `unsafe extern "C"`. Thirty-two occurrences selected the seed digest and thirty-two selected watch's digest. This is neither introduced by combining authors nor evidence of a Rust compiler error. In a separate local check, `rustc 1.93.1` accepted an isolated equivalent declaration under edition 2024 with `--crate-type=lib --emit=metadata`. The experiment did not compile the composed repository. Sixteen candidates had all eleven paths available, and all sixteen still reported that diagnostic. A fixed eleven-path seed request was unavailable. The eleven-path full composition request completed with `parse_error`.

## Held-out scope control

The synthetic control uses the real `examples/integration/watch.py` path and two edits on a common staged base. The two sides insert balanced triple-double and triple-single strings on alternating lines. In isolation each input parses cleanly. The first Git base does not contain the path. Composition returns one whole-file conflict and syntax correctly reports `unavailable`, falsifying the forecast that this projected byte sequence would be produced on that base. The follow-up uses the same path, same fixture source and same edits anchored at `68ced4d352457ef5aaa01f86e7adf314d6c07bf2`, whose Git tree already contains the path, exercising a different merge route. The follow-up composition was conflict-free, produced bytes different from either author’s input, and reported `unexpected syntax` at Python line 52, byte column 1. The two results distinguish merge-route eligibility from the grammar/byte projection premise.

## Replay

Run `python3 replay.py --vepo /absolute/path/to/vepo --repo /absolute/path/to/vepo/checkout --scratch /existing/scratch/directory --output /absolute/path/to/evidence.json`. The checkout or a connected Slot must expose the pinned Git objects and saved Deltas. The script clones Git without checking out files, snapshots SQLite through its online backup API and copies CAS bodies. Compositions and fixture refs live only within that disposable copy. A rerun binds fresh full output IDs, which can vary with provenance. The input IDs, forecast checks, outcome catalog and counts carry the comparison. The captured evidence records the binary SHA-256, exact author and composition IDs, all file payloads by index, separate scope checks and counters.
