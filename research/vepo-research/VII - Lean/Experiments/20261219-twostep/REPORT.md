# Sharp quadratic arity with incomparable inputs and two-step distances

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Decision

For d ≥ 2 incomparable visible sources and finite shortest costs at most two, the smallest universal arity cutoff for full history substitution is

    d + floor(d²/4).

Old tests compare the winning ID and total cost or absence. The extension observation compares the ordered maximal list and the raw and reduced winning IDs or absence. The arity counts operands with repetitions. Even allowing all legal fresh vertices in all shorter requests can miss the boundary. At cap three the previous longwords family already requires exponential arity.

## Lean correspondence

Envelope.Binary.Flat means zero self cost with no other zero, visible reach only to self among visible IDs and shortest costs ≤2 on reachable pairs from the interface. Missing entries are allowed. In BinaryLaw.complete the cover is any finite list containing the sources. Duplicates give a conservative bound. For Pure versus ExactTo there is no bound on target IDs, no triangle hypothesis, no path uniqueness and no bound on nonshortest routes. BinaryLaw.quadratic uses the additional common finite Bound on source and target ranks and interface-only row origins to invoke full. BinarySharp.sharp uses Length.SameTo and the same Path, Legal, Separate, Same and lexical order as the previous experiment. It concerns joint observations. There is no separate lower bound for the reduced answer alone.

In a word with at least two distinct sources each feasible candidate has costs one or two. Fix any candidate on the left and write p for the number of distinct sources at cost two and q at cost one. BinaryPack.pack keeps all sources once and adds p copies of each cheap one. Its score is at most length plus p. A feasible rival losing at one cheap source pays at least length plus p+1. By exact agreement on the packed request the right side supplies some rival doing at least as well as the candidate in score and rank. It therefore costs no more at every participating source. On the original counts the rival still does as well, since equality requires equality at every source and preserves the tie. BinaryLift.mixedImprove uses this argument in each direction. The common support handles absence and monoImprove handles a single repeated source by the diagonal. Maximizing p+q+pq gives the cutoff.

BinaryDAG.order and routes certify a unit-edge DAG on 3d+1 available IDs. Source x has its own intermediate node, unusable in mixed words. The last sink costs two from sources below p, one otherwise. Each of the first p rivals costs one except that its corresponding source cannot reach it. Each remaining rival costs one except two at its corresponding source. Deleting the last sink leaves every other route unchanged. BinaryRace.necessary and wins characterize a last-sink win exactly. All first p sources must occur, and each of the other d−p counts must strictly exceed the total count of the first group. BinarySharp.floorSize bounds the length, sampleNeed attains it and critical proves deletion equivalence precisely below d+p(d−p). Setting p=floor(d/2) gives sharp. The bounded history law lifts this to extensions.

[Dichotomous collective choice by Bogomolnaia, Moulin and Stong](https://www.ruf.rice.edu/~econ/papers/2003papers/09bogomolnaia.pdf) studies the highest approval totals and efficiency. Subtracting the common baseline gives the familiar binary scoring problem for a fixed mixed support. The contribution here is the exact count bound and its realization with missing entries, shared ranks and all extension probes. No priority claim.

## Challenges and controls

A fresh Sol independently proposed reducing expensive counts to one and capping cheap counts, plus a proper-support masking construction. It supplied the following obstruction to dropping incomparability. With edges b→j, j→a, a→i, j→i, i→h, b→h and a earlier than h, compare deletion of h. Visible sources a,b yield common cost vectors (0,2), (1,2), (2,1). Three copies of b and one of a are necessary. This finite control is replayed in twostep_control.py. A separate Sol reviewed the theorem scope in four read-only commands and confirmed the distinction between exact old tests and extended observations. Inference costs unknown.

twostep_control.py computed graph distances and checked 11,865 count vectors, including seven extension patterns and priority reversal at equality. The balanced four-input control drops to six operands when a tie favors the special. twostep_fixture.py builds a disposable native four-input graph, assigns sink roles by sorted IDs and independently reads its stored parent links. Extra ancestors above the sinks mean the entire native graph need not satisfy the two-step cap. It aligns source roles across versions because IDs depend on ancestry. BFS gave the specified distances and agreement on all 21,840 ordered words of lengths two through seven. Multiplicities (1,1,3,3) switched the raw winner from rival 2 at 11 to the special at 10. The reduced winner stayed rival 2 at 5. Both CLI compositions returned marker 1 with no conflicts. This checks graph correspondence only. The raw switch is computed from stored links and does not certify Rust behavior or establish a changed CLI result.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf, pinned CLI and MCP 2bb27f6. Guarded op 3244 from 5ef8f4773c4d96ace2ed1738d17489a66903add851f8d81f6e7fa561a21b366e to 103f948d7c2cc8dd272a353e3377a1ed3168feb3ba8b852a600f07bb666bc7f6. Sync and 404 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Configured formatting passed with host lock advisory and no Rust tests selected.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-twostep/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/twostep_control.py
    python3.13 -B research/lean/twostep_fixture.py
    CHECK_CHANGED_FILES="$(vepo ls 103f948d7c2cc8dd272a353e3377a1ed3168feb3ba8b852a600f07bb666bc7f6 research/lean)" vepo check

Next test polynomial elimination of impossible supports, then generalize with linear constraints and revisit comparable-source arity.
Pinned Lean 4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36), Std. Clean audit checked 1,721 theorems in 334 modules. 106 axiom free, others within propext, Classical.choice and Quot.sound.
