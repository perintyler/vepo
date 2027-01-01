# Closed support of unit edits in an ordered parse tree

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same pinned C implementation and restricted unit edits as union231. A specialization of [change propagation](https://arxiv.org/pdf/1106.0478) in which the exact affected set needs only two neighboring edits per occurrence. Here the claim is about the implementation's marked nodes, without asserting minimal semantic necessity.

## Support theorem

For occurrence v let [L,R) denote its full extent including padding and h its lookahead. Let C be the minimum of document length and all R+h on the root-to-v path including v. Its ordinary edit support is exactly [L,C). For a zero-width child beginning strictly after its parent's left boundary, also include L−1 if h>0. Carry this extra singleton down its zero-width descendants while all their lookaheads are positive. No other source position marks v.

For p≥L all ancestors start no later than p. An ancestor containing p forwards the unit change to its containing child and an effective no-op to earlier children. An ancestor ending at or before p accepts that no-op just when p<R+h. Intersecting these conditions proves the interval, since all ancestor caps are at least R. For p<L, a positive-width child starting at p+1 or any child starting later stops propagation. The one exception is a zero-width child at p+1, which receives the saturated no-op at its own origin. That is a delivery, not yet a mark. The subsequent pop excludes it at zero lookahead. The seed's parent contains p and the event can then propagate only at this same coordinate. Sol and the synthetic test distinguished these two phases. Multiple same-point unit updates do not change geometry or dispatch conditions, so take the union of these per-byte tests. These finite interval and propagation identities are Lean targets.

In left-to-right preorder L never decreases, including zero-width siblings. Read descending input changes from the back, consuming all positions below L. Check the successor against C and, if eligible, the predecessor for equality with L−1. Pruning an unaffected subtree is sound by native propagation. For k sorted distinct changes and B children inspected this costs O(1+k+B) support work. Recursion uses O(height) stack, with occurrence-level copy-on-write and associated reference-count costs. The prototype reserves a fixed array of 1025 integers. No full-array clear or length-n suffix index. Comparing overwritten wire regions, native parser work, output and other caches remain separate.

## Evidence

Python 3.13.12 finite.py all. A direct scalar translation of the native child loop versus closed support on 15645 synthetic ordered trees including nested zero-width children, variable lookaheads and exact-boundary cases. 1192097 occurrence-position comparisons. 14901 encountered special deliveries would be rejected at zero lookahead.

Apple clang 16.0.0 -O0. build.py SCRATCH then test.py SCRATCH/probe. Same 2020 parses and 769695 child checks as union231, 208262 scanner visits. All 50 measurement and comparison rows match after allowing for the replaced index counter. On the 992-letter case 34 cursor advances replace 31465 dense index iterations. On saved Vepo order 425 replace 7812, and on ties 2790 replace 28861. On malformed inputs 3999 replace 4248, with 4008 changed bytes supplied. A cursor need not reach the final change. The independent native old-tree and exposed node comparisons still pass.

The next question is whether any changed tree copy is needed when the parser consults only the change flag at selected reuse candidates.
Evidence manifest SHA-256 cf08d1b1afa4c62492c43bb2280e3418495fbaca2ccbd4568bc5e992d7da01c8.
