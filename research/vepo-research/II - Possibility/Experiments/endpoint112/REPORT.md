# Exact cache misses from two endpoint observations

Suppose only the two real endpoint lookup caches are available. On the whole-file products of navigate105, what minimum number of spelling traces must miss both caches when importing exactly k new files? Count the ties as well. These are observer-specific misses, with no compiler or runtime implications.

Let S be the new file set. Compute read sets A and B at the old and new endpoints for each root by concrete guarded closure. A root reading nothing on one endpoint always reads nothing. Otherwise A and B intersect by the first read, also checked directly. Deterministic replay identifies a hit exactly with avoiding A or containing B. These conditions are disjoint. The miss indicator is a [directed hypergraph cut](https://arxiv.org/abs/2001.02817), one exactly when S intersects A and excludes a member of B. This reduces the optimization to maximizing weighted monochromatic terms at fixed cardinality. Signs matter. No other reads are needed to construct the terms.

Sol endpoint112 gave two sharp limitations. One root reading both of two files charges 0,1,0 across cardinalities. No multiplier can select size one, even with ties. More generally every multiplier lower bound interpolating endpoints is at most zero throughout. Roots for the edges of a graph realize minimum bisection. A root reading x then y only for x=0 charges 01 and accepts 10, refuting a static touched-set score. Direct exhaustive tests passed on 120 tiny guarded graphs including cycles (seed 11201 for random graphs, plus the explicit trap).

The prediction of fewer than 150 multiple-file signed terms on three pairs failed. Only 402 qualifies. Across 24 samples per pair (seed 11202 including singleton changes from both endpoints), direct checks agree with the formula. Relaxing all guards to possible edges overcharges, by up to 2489 roots on one 021 input. This is a difference in observer cost, not wall time.

|Pair|Varying roots|Aggregated nonunary terms|Max width|All wide terms share|Largest residual component|
|---|---:|---:|---:|---:|---:|
|402|1585|94|39|24|18|
|513|1615|153|49|26|32|
|604|1791|183|78|15|49|
|615|1637|172|71|15|42|
|021|2781|231|122|89|74|

Exploratory second pass chose width at least ten after inspecting width histograms. On 021 every one of 100 wide terms contains the same 89 digits. A primal table for the broadest factor has 2^122 assignments. Even after removing wide terms, enumerating the largest connected component is unattractive. The wide terms vanish on every mixed assignment to the common core. Next test exact cardinality and tie optimization by residual subproblem caching and independent component convolution.

Private 47e5dd96b54a3d92947a6ecb597840dc2498b267b0995fe217a8bc457dec7d5e. Frozen whole87 and moment88, CPython 3.13.12, bash "$E/replay.sh" for endpoint112 from Slot. Stages exercised separately and wrapper syntax checked. Max first pass edge visits 3211457 and max second pass 239328. Evidence 0e631eb194053ca53034251291e69bd61b511453da71afe50be91ab6c12d229d.

    021 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b d6036f206787580a4b0f6d8548b43e1579589ecf
    604 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
    513 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    615 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    402 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
