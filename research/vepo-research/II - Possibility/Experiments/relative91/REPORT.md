# Compute only the differences needed by a coverage proof

Same binary whole-file model and D(0) as lift90. Use broad endpoint syntax, all tracked Rust files under crates, terminal spelling reach, per-path bags with multiplicity. For a chosen primary root A determine every pair (secondary root, file) for which some source reveals the file through that root but not A. These are the exact exception sets of lift90. The free sets use only primary-always digits absent from the static possible secondary reach.

|pair|primary|visits including primary|back89 reverse visits|secondary roots with exceptions|linear certificate|
|---|---|---:|---:|---:|---|
|021|main|12037|overflow|407|unresolved|
|021|run_cli|12513|overflow|407|unresolved|
|604|main|6424|415581|220|exact|
|513|main|4783|209823|98|exact|
|615|main|5694|332246|146|exact|
|402|main|5175|168908|34|exact|

Compute primary reveal predicates A_j by forward symbolic reach once. For each file j propagate the **complement** of A_j backward from all names directly revealing j. Conjoin edge literals before taking unions. Skip vertices reachable by unconditional paths from A. For each assignment the least fixed point adds exactly the roots with an enabled path to a revealing name when A_j is false. A path through an omitted vertex under that condition would make A_j true. Record just whether this predicate is satisfiable per root. Compare [decision-diagram reachability](https://www.tvandijk.nl/pdf/2017spin_distributed.pdf). This changes the computed output. Unlike the full reverse pass, it does not count traces of all roots. Costs exclude identical discovery and static projection work. No speed or compiler inference.

On 021 the main run uses 13960 nodes, 30665 Apply entries and 2624 moment states. Both primaries have 4981996002116168838264600729642598400 traces. 166 secondaries violate the simple rank capacity. Each has 4–8 exception bits with only 2 static free digits. The bound 2^123 from whole87 remains. All other pairs reproduced exact earlier exception sets and certified the lift with seed 9001. Sol relative91 supplied a negative control. If two roots call a revealing name under the same guard, discarding the primary complement once it is satisfiable would report a spurious exception. Checked that case and 44842 exhaustive root-assignment probes in 210 random systems seeded 9101.

Private 0b214981bc7f98acf622517dd5e319930f99316d9961f782a2eeeeecb360f25b, Git d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 9d5be50e70665c3676836c8d81e15007d2045b35197c6b3d165b227193aa4256. Uses frozen moment88 and lift90. From Slot bash "$E/replay.sh" for relative91. CPython 3.13.12. Stages exercised separately, wrapper syntax checked.

    021 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b d6036f206787580a4b0f6d8548b43e1579589ecf
    604 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
    513 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    615 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    402 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b

Next distinguish simultaneous and incompatible exceptions, and determine whether the gap is intrinsic or a restriction of the linear representation.
