# Synthesize minimum dictionaries with just two addresses per query

On 402 and 615 the fixed dictionaries of navigate105 provably require three entries at some inputs even allowing arbitrary routing (forced107). Changing the filling preserves minimum dictionary size yet reduces the **optimal** worst count to two. On 513 this gives a much simpler alternative to joint108. On 604 the new sufficient test abstains. Same real whole-file source observer, graphs and minima as navigate105. Every root collectively fixes all file choices on these pairs, so one address is impossible at these sizes.

|Pair|Set before second lookup|Individual filling rows, output ← donor|Outputs sharing one donor|Shared donor|
|---|---|---|---|---:|
|402|none|40 ← 3, 42 ← 5|9,10,11,15,17,19,22|6|
|513|4|none|14,21,22,23,24,27,35|6|
|615|55|3 ← 1, 11 ← 8, 56 ← 10|2,12,21,33,38,42,51|61|

## Argument

A root's exceptions are the bits it reads that main misses. Compile their predicates by relative reach. Use one entry per main trace. Fill unread digits from the specified always-read donors, default zero. A query x matches an entry on a root precisely when it agrees with x on that root's trace mask. The first address is main's entry. It fails on a root iff at least one actual exception has a wrong fill. This can be tested from precompiled predicates.

Find common donor coordinates that main always sees and every root with any possible exception never sees. Initially exclude the support of all primary read predicates. This unmodified test works on 402 only. For the refinement set a subset of common donor controls to one. Verify that main only gains observations and remove the remaining support of the restricted primary read predicates from usable donors. This preserves every potentially missed trace while changing the usable donors. For each remaining exception digit b, give it an individual donor if there exists a root and source such that b remains exceptional after normalization and that same root had any other original exception there. Compute by restricted diagrams and conjunction. All others can share one donor.

For the second address normalize x, set each individual donor to the requested output, and flip the shared donor. Take the entry for the resulting main trace. Any missed root now sees its read bits retained or individually filled, except possibly a shared output. If such an output is still needed, it was the sole original exception. The first entry failed there so the flip gives exactly the requested answer. Thus both addresses can be computed without knowing which roots will use them. This is related to [variable strength covering arrays](https://arxiv.org/abs/1901.05386) with both adaptive projections and a joint two-entry constraint.

Sol twins109 supplied a sharp worst-case donor bound without normalization. For k≥2 nonisolated outputs take roots observing every pair, plus one isolated singleton. Let main observe only the donors. From any filling pattern p change one or more clique coordinates and the singleton. All pairs incident to a changed coordinate are missed and together require the entire new clique pattern. The singleton forces its opposite value. A three-step cycle through distinct clique patterns returns to the same clique pattern while flipping the singleton. Thus all 2^(k+1) patterns must occur, even for nonlinear fillings. Exhaustive check on the 255 nonempty images for k=2. Isolated-only control uses one donor.

## Replay

Private 69ecd2b1b324aaa681e0ab85b71843987b09b85fa6fd8285f4407db5ad69f750, CPython 3.13.12. From Slot bash "$E/replay.sh" for twins109. Stages exercised individually and wrapper syntax checked. Frozen whole87 and moment88 inputs. Fourth pass checks all roots directly on 32 inputs per success including endpoints and original router witness, seed 10901. 356,620,642 secondary rescues respectively, under 1.48M graph visits per successful pair. Scope excludes timing and compiler inferences. Evidence ddc203bcf87992ade760f816204891bbacd912172245cd9515cae6a88e377d38.

    021 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b d6036f206787580a4b0f6d8548b43e1579589ecf
    604 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
    513 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    615 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    402 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b

Next decide whether the five remaining donor bits on 604 can handle five paired demands plus an isolated class through conditional availability.
