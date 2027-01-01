# Dispatching arbitrary candidate assignments to known leaves

After each oracle reply, insert a labeled binary subcube. Assume all replies are distinct leaves of a single coordinate decision tree, reporting the exact tested literals without repeats but omitting their order. For n coordinates, k arrivals and S tested literals, we can answer arbitrary point queries in O((n+1)(1+log k)) time, after O((k+S)(1+log k)² log(2+n+k)) total construction time and O(k+S) words. A miss is exact. Keep original labels and identities with the literals. This lets speculative schedules such as focus25 share a single guard across every proposed witness. It does not itself find an uncovered witness.

## Why the index exists

Every subfamily with at least two leaves has a coordinate fixed by all with both values present. Take their first divergence in the true tree. Split the batch on any such coordinate. Restricting the true tree to one side and deleting that coordinate leaves a witnessing tree for the remaining literals in that child. No two leaves there can merge because the deleted value agreed. Recurse, retaining all residual literals at singletons. Lookups follow split tests, then check the residuals. All tested coordinates are distinct on a path. This also proves a useful converse. A successful build witnesses pairwise disjointness and embeddability as exact leaves in a tree with other space filled by arbitrary extra leaves. For a singleton, check its remaining coordinates in sequence and fill the offshoots. For internal nodes use the chosen split. A failed static build on the complete family refutes this promise. Separate successful batches alone do not certify cross-batch disjointness.

Maintain a dictionary of the remaining signed coordinate incidence lists and buckets of coordinates by total occurrence count, excluding coordinates seen with just one sign. An entry of the full-size bucket is a separator. Remove the pivot from each affected row. Move only the smaller child's residual literals and rows to fresh dictionaries, leaving the larger child's dictionaries in place. Each literal is deleted at most once and moves at most floor(log₂ k) times per build because each move halves its family. Each separator pays for its row enumeration by removed literals. Balanced maps, deletion of empty buckets and iterative traversal suffice. Keep immutable batches at the set bits of the arrival count. Merge all levels involved in a carry into one new static build. Each row participates at most 1+floor(log₂ k) times. Keep raw rows for rebuilds and discard superseded structures. This proves the bounds including rebuilding, though a single insertion may be expensive. A fresh Sol challenge independently derived this argument. Candidate Lean targets are the restriction lemma, the converse and the move budget.

The three-bit partition 00*, *10, 1*1, 011, 100 has no common coordinate, so disjointness alone is weaker. Use exact scans on failed batches for a promised disjoint partition. Arbitrary overlap invalidates the counting-based scheduler's arithmetic. No native parser property is assumed. Independent labels still require one call per cell for complete reconstruction.

## Controlled operation counts

Python 3.13.12, seed 261219, run python3.13 -B guard.py | diff - first.txt with sibling frozen focus25/focus.py SHA-256 73b389696100849726e5490a90b018ed9c10554e4bf0553b61ddbae5130face3 and atlas24/atlas.py ac42c65093b05c666d6c12a49ee823767f10fef2d92bf2dbb77d72fe8570eaa6. Model reference 9c40f99c0bd4bd31382e8218e1ef8c3ec1d4a9fce45ec2f0304d853c66ef5704 from Git d6036f206787580a4b0f6d8548b43e1579589ecf with clean Vepo 2bb27f6, no native change. The script uses Python dictionaries and recursion, including empty count buckets, allocation and tombstones. Its abstract edit counts give neither worst-case dictionary performance nor a memory measurement.

In 600 small shuffled families, 6,664 incremental insertions and 474,642 exhaustive post-insertion lookups agreed with direct membership scans. None of 480 tree families failed construction. The 120 crossed controls led to 40 failed batch builds with 10,550 fallback row inspections. The separate five-cube static check always rejects. Ten structured cases each ran with zero and three modular sketches. Both guard implementations issued identical oracle requests in identical order and recovered all labeled cells.

|family, sketches|old literal init + updates|new builder edits|bit requests|splits + residual probes|conditional fallback literals|
|---|---:|---:|---:|---:|---:|
|80 opposed, 3|2,417,354|73,031|67,100|29,861|6,144|
|80 opposed, 0|363,170|74,495|6,638|16,656|189,284|
|80 zero tail, 0|3,400|23,764|3,320|10,241|0|
|8-bit points, 3|1,430,470|38,672|20,552|7,880|79,328|

A builder edit touches multiple dictionaries. A bit request includes idempotent assignments. The first line includes 160 builds on 6,638 original literals with 25,905 literal insertions at initialization and 19,943 moves. Its 264 guard queries visited 714 batches. Both arms additionally paid for the common moment logic and four conditional fallbacks. The single-chain control strongly favors the simpler guard. Avoid equating these units to wall time. Simulated oracle scans, verification, inference and actual implementation memory have no measured cost attribution.

[Bentley and Saxe](https://www.sciencedirect.com/science/article/pii/0196677480900152) give the static-to-dynamic method for decomposable search. [Filmus et al.](https://www.combinatorics.org/ojs/index.php/eljc/article/view/v30i3p29) study irreducible subcube partitions. The contribution here is the unordered leaf batch construction, its amortization and controlled integration with adaptive witness selection. No priority claim. The hardest remaining step is to generate all witnesses cheaply even on unbalanced hidden trees without an order oracle.

Evidence manifest SHA-256 c38955ed4b27a367c1a53128936943da6282187256b73bfd9afb78d58152be71.
