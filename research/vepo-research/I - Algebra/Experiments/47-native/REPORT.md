# Bounded shortcuts in the native ancestry reader

Changed only crates/vepo-core/src/store/ancestry.rs, saved by one guarded Vepo edit from c7a1f6efa9700448d4980ae42deb2d11b91bddcfa17bb6bc6da9047e28b57315 to 13913b00c2c9492037253187c1b8052daef1c332a374f0800da8b74766980f1c, operation 3152. Slot 19 sync, immutable MCP digest and all 110 overlay paths checked for bytes and modes. Git d6036f206787580a4b0f6d8548b43e1579589ecf, CLI and MCP clean 2bb27f6 matching upstream main at comparison. Private research candidate only.

## Contract and proof

Keep two distinct source IDs, immutable readable finite DAG, complete outgoing rows, positive integer multiplicities, representable full scores. Preserve ordered maxima, minimum total parent-distance ID with multiplicities, and unit-weight comparison on both maxima when present. Least ID breaks ties. No guarantees of identical access traces, validation of unopened rows, corrupt object diagnostics, timing, or answers to arbitrary later queries on the truncated graph. No persistent edges removed.

Keep the existing cheap cuts and geometric schedule from 27. At a probe both known BFS rows determine maximality if comparable. Otherwise require equal pending reachability. An unread path from either source back to the other would then close a cycle. For each source the cost of any path containing an unread edge is at least its revealed distance to the nearest pending vertex plus one. Call those bounds l,r. For each required weight pair compute the best known key. Require strictly lower cost than the weighted sum of l and r, excluding all fresh rivals regardless of tie. If even the cheaper single contribution exceeds the known optimum the old certificate already applies.

For each revealed rival charge per source the smaller of its revealed distance and the respective bound. A change of winner must beat the known key because the winner itself can only improve. Ignore the winner and fixed maximal tips. Every other candidate has been marked as a parent, including a nonmaximal tip. For all rivals still beating the incumbent on optimistic score and actual ID, prove that they reach every pending vertex. Any hidden edge on a new path to such a rival would then close a cycle. Apply the same test to both weights when needed. Saturated sums cannot admit a saturated best. When the best is finite and smaller than saturation, a saturated optimistic rival cannot beat it. Sol native_review independently checked these conditions.

Use one bit per exit up to 64 for that last test. Larger frontiers with threats fall back. OR only proved bits from parents into children, sweeping backwards through discovery order up to three times. This order may miss edges in a single pass. Missing facts only cost savings. Unlike a general [DAG reachability index](https://arxiv.org/abs/1611.02506), these are positive local certificates for a single invocation. The sum of probe work stays linear in the expanded prefix size because at each power of two expanded rows m there are at most 4m revealed edges at a probe, and every vertex is a source or edge endpoint. The pass count is an empirical budget. Width and passes are independent of correctness.

## Evidence

On 106 actual merge-parent pairs in a 469-commit Git DAG across three deterministic edge orders and five multiplicity panels, the paired standalone Rust replay compared both returned base IDs and the ordered heads against the prior saved code. It used the same methods extracted intact with integer IDs in full Git lexical order and an in-memory provider. All 1,590 answers matched and no query used more calls. Calls dropped from 72,124 to 49,485, saving 22,639 on 530 queries. These are repeated panels, not 1,590 unrelated histories. Count reduction does not establish speed. Additional ID and arithmetic work can cost more on low-benefit workloads.

|order and repetitions|27 calls|new calls|new modeled BFS visits|new modeled mask edge visits|
|---|---:|---:|---:|---:|
|Git 1,1|3338|3306|10909|0|
|Git 257,1|5755|3370|11235|2526|
|reversed 257,1|7508|3273|10543|2690|
|sorted 257,1|7029|3334|11064|3013|

On the predicted reversed arm 56.4% fewer provider calls, with 45 mask attempts. One sweep alone would require 4,838 calls and two 3,298. Three matched 43's exact stopping counts on every panel. This is an in-sample budget choice. choose.txt lists calls for one, two, three, four and up to 64 passes, then the alternative of requiring full reachability with one, two, three, four and 64 rival slots. Its extra-work counts cover the union of schedules. count.txt separately models the implemented schedule. Earlier trials 43 and 45 give chain-only and exact controls.

188,562 further Python model comparisons, including four-vertex permutations, pending subsets, random traversal prefixes and the adversarial 44 constructions. All 83,218 positive probes matched 30. Model checks are separate from Rust. The configured gate passed workspace formatting, all-target core Clippy and seven selected ancestry tests, 47 other core tests filtered out, no additional dependent matches. Includes a real ID tie needing deeper reads, a skew shortcut back into a known path, 2/64/65 mask widths and the original tiny exhaustive ordered-list check. Host lock mismatch advisory. Full workspace tests unverified.

## Replay

Rust 1.93.1 and Python 3.13.12 with X set to Algebra Experiments. In the assigned Slot, assertions enabled and pipe failures propagated

    export PYTHONPATH="$PWD/research/delta-algebra:$X/26-frontier:$X/43-floor:$X/44-width"
    BA="$X/47-native"
    for x in choose count negative audit verify; do python3.13 -B "$BA/$x.py"; done

Compare to choose.txt, count.txt, negative.txt, audit.txt and verified.txt. verify.py expects the materialized saved revision. For sequenced Rust use a fresh receipt destination, never rerun the historical dispatch script. With ID set to the full candidate above

    export CARGO_BUILD_JOBS=2 CARGO_PROFILE_TEST_DEBUG=0 CARGO_PROFILE_DEV_DEBUG=0 CARGO_INCREMENTAL=0 RUST_TEST_THREADS=1
    CHECK_CHANGED_FILES=crates/vepo-core/src/store/ancestry.rs vepo check "$ID" -- store::ancestry:: --test-threads=1
    python3.13 -B "$BA/replay.py" | diff - "$BA/replay.txt"

Next use held-out history and account for actual acquisition and local scoring cost separately before considering wider use. Avoid any cross-view cache inference from correct ancestry on readable graphs.

Evidence manifest SHA-256 836cd472a7bb77a401ac394f1667f826cf25f0d35bc85e6ee3d0aa511eeb0236.
