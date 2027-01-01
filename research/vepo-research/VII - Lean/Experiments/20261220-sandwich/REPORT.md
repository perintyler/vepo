# Exactly which distances survive

RangeOrder.upperWitness and convex require only per-word improvement of attainable score and ID pairs, allowing the candidate to change. If every upper optimum is still attainable below, the reverse improvement follows by optimality. This covers absence. RangeGraphs.interval lifts the result to edge inclusion. correlated needs only a legal sample bracketing each legal graph by two sample members. If exactly one of 1→0 and 2→0 is possible then the mixed word has no common candidate in either world. Their union introduces one. Using an illegal endpoint may falsely suggest ambiguity.

RangeCells.cellLaw specializes to pointwise row inclusion. For each visible x and each c winning some upper word starting at x, the lower row must admit the upper minimum length to c. Necessity follows by splitting the total and bounding each summand from below. Sufficiency moves each occurrence to the front by permutation, then reconstructs the winning total. This criterion permits hidden distances to change subject to inclusion.

With visible 4,5 start with 4→2→0 and 5→3→0, add both direct links to 1, then both to 0. On [4,5] the successive pairs are (4,0), (2,1), (2,0). Endpoint IDs agree on every word by self and common-candidate inspection. Visible maxima never change. Comparing scores catches the flip. Independent Python control through length four on 81 intervals found 32 uniform signatures including 12 with changed hidden rows.

20 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f. Round 2 Computation 02a2fe72beb4f432550a2ae9d9cf0ec0c2c3bed49c84b962b3dd0b02a2cd93ee and Possibility 61178e220f228c799abec650b9448eebaca0ee7383213e8db50204841552e2ea.

## Interpretation and review

Round 2 Algebra's fixed visible interface becomes visible ids. expose admits a natural length for every walk from a visible source to a candidate, with a zero walk at self. Pure compares Best on every visible word of length at least two, including repetitions and absence. The order is total cost then natural ID. Substitutable covers the earlier separated future model with maxima, raw and reduced winners. This is a static finite graph generalization allowing cycles. It fixes the same ranks throughout. Foundations' continuation tests motivate the converse, Possibility's complete key becomes equality of response functions and Computation's reuse is instantiated by a cold trace simulation under explicit capacity assumptions. No inference about storage weights, runtime, unresolved future graph transitions or the Rust implementation.

[Libkin, Certain Answers as Objects and Knowledge](https://homepages.inf.ed.ac.uk/libkin/papers/aij.pdf#page=1) develops certain answers via possible worlds and information orders. Here the target is equality of the entire scored answer including absence. Our earlier Pending.Certainty handles fixed queries with unresolved parent stars. This synthesis handles a continuation class, two graph bounds and a one-sided certificate. No general priority claim.

A fresh Sol challenge independently identified lexicographic monotonicity, a one-sided optimum test, sufficiency under correlations and eligibility masking. Its proposed repeated-letter example fails because self costs zero. Repetitions are legal. The distinct-source control in range_order_control.py replaces it. A separate Sol inspected all nine modules, confirming the inclusion, stable domain, readiness and lower-book qualifications. Both assignments recorded at M313 with costs unknown. The common trust boundary includes snapshot identity, edge inclusion bounds and ID ranking. See RANGES.md.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3652 from 6895e8ff01045df4c8515c2d3174e40156ac3d1b5df3e8b0be6225195ffa0983 to 208a6cbaa7b77fd55ade71428795297b051ddb97b61cb89051345a4938498a6a. Sync and all 1923 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. The RangeReplay closure rebuilt 150 modules with 688 named theorems under warnings as errors. Axiom counts overlap, with propext 634, Classical.choice 592, Quot.sound 612 and 54 axiom free. All five controls passed. The archive hashes include the private proof inventory for version identification. This verification concerns the named closure only. Python 3.13, deterministic enumerations, fresh disposable IDs vary.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-sandwich/EVIDENCE.sha256"
    python3.13 -B research/lean/library.py check Envelope.Interval.reuse
    python3.13 -B research/lean/range_controls.py range_order_control
    CHECK_CHANGED_FILES="$(vepo ls 208a6cbaa7b77fd55ade71428795297b051ddb97b61cb89051345a4938498a6a research/lean)" vepo check

    python3.13 -B research/lean/range_controls.py

Next decide all histories with one audited upper book.
