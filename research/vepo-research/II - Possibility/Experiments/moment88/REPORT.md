# Exact trace counts without emitting a trace

For each binary whole-file pair, select the spelling with lexicographically greatest (possible width, mandatory width, name) and count the distinct recursive lookup traces exactly. Select also the reverse width priority when different. Seven exact results. In each of the five pairs a single spelling raises the prior zero-miss dictionary lower bound to within a factor of four of the constructive binary upper. Width denotes number of files and logs are base two. No assumption of independent reach.

|pair|root|maximum static lower log across roots|actual distinct trace count of selected root|log count|linear upper log|
|---|---|---:|---:|---:|---:|
|021|run_cli|112|4981996002116168838264600729642598400|121.906135|123|
|604|main|58|78446527034305353351168|76.054128|78|
|513|main|43|318583494148096|48.178665|49|
|615|main|54|815715053746721390592|69.466627|71|
|402|main|36|377957122048|38.459432|39|

On 604 and 615 the reverse priority instead selects serve_stdio with log counts 65.932262 and 60.408283. Same pins, parser, whole product and caveats as whole87. These observed counts do not imply that a compiler must evaluate that many distinct results, or that a dictionary meeting the lower bound exists.

## Identity and algorithm

Each lookup yields bags of exact function bytes per path under a spelling. The two endpoint bags on each file either agree or reveal that file's bit exactly. Targets are determined by those answers. Recursively follow calls by their terminal spelling, visiting each name once. The preimage of a trace revealing w bits has measure 2^(-w) on the uniform product. This follows by first disagreement, transferred from R16 Computation. Thus its contribution to the expected value of 2^w is exactly one. The identity applies to adaptive, cyclic lookups and includes absence.

Each call edge is unconditional or guarded by a file literal, with parallel alternatives combined by union. Propagate Boolean reach predicates from the root to the least fixed point using reduced ordered decision diagrams, giving unconditional facts priority. The edge relaxation adds exactly the paths through a reached node under their edge conditions. Fixed point captures all finite paths by induction. For each file take the union of reach predicates of all names revealing its bit. Compute the exponential moment by Shannon splitting the multiset of file predicates on the earliest remaining variable. Retain duplicates. Remove false constants and multiply by two per true constant. Exact scaled integers use denominator 2^n. This avoids constructing a diagram with one leaf per trace. Compare [symbolic reachability with decision diagrams](https://www.tvandijk.nl/pdf/2017spin_distributed.pdf) and the inverse probability identity behind verified R16 Foundations. This is an application and synthesis. Intermediate diagrams can grow exponentially.

Sol moment88 challenged marginal replacement. Reveal m control bits, then reveal m payload bits all gated by the first control, or each gated separately. Reach probabilities agree file by file. Counts are 2^m(1+2^m)/2 and 3^m, checked through m=10. Exactness also checked on 320 random guarded graphs including cycles, 20400 assignments, seed 8801. Real endpoints checked against direct reach, static bounds checked at every selected root. Peak per-root counts 7459 nodes including terminals, 16355 Apply entries, 11141 edge visits and 2624 moment states. Stage repeated the first 346 projections after an order assertion caught provider insertion order versus sorted name order. Full run then rediscovered 965 projections plus controls. No wall clock or physical work savings inferred.

Private 0b214981bc7f98acf622517dd5e319930f99316d9961f782a2eeeeecb360f25b, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CPython 3.13.12. Evidence 56c6b49305af3f9f930e11de11909e0c41eb707f5ac0b70fe410104923c42d92. From Slot bash "$E/replay.sh" with E naming moment88, optional obligations11 and search14 caches. Stages exercised separately, wrapper syntax checked. Whole87 evidence 98f2e9e4a4c8ca18aa8dab3148778b9e37bd4890d4250e5119aaf87b48fcf6f5.

    021 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b d6036f206787580a4b0f6d8548b43e1579589ecf
    604 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
    513 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    615 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    402 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b

Next recover the entire exact reach matrix by propagating backward once per variable, then use it to compress the constructive upper bound.
