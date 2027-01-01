# Exact selective transfer frontiers on four pairs

Among whole-file mixtures importing exactly k changed paths, minimize the number of spelling lookups served by neither real endpoint. Each saved JSON curve gives for each k the minimum, exact tie count and least numeric attaining mask. Endpoints and graph semantics as in endpoint112. All four successes checked witnesses at all k by endpoint masks and at floor(n/2) by direct closure. The largest pair 021 remains open. A miss does not establish a compiler execution.

|Pair|k|Minimum misses|Ties|Static degree states|Dynamic states|Core states|
|---|---:|---:|---:|---:|---:|---:|
|402|23|1103|3|850|296|221|
|513|28|303|1|2252|601|478|
|604|40|744|8|cap|2872|2751|
|615|36|724|15|cap|1493|1391|
|021|75|open|open|cap|cap|cap|

## Method

Give a positive reward for each all-zero old support or all-one new support among varying roots. Aggregate equal signed terms. A binary branch removes falsified terms, shortens compatible terms and extracts fully earned constants. Merge identical residual terms. Memoize by remaining mask and weighted residuals. Dynamic mode splits on greatest incidence in nonunary terms, favoring smaller neighborhoods on ties. Solve disconnected components separately. At each cardinality retain best score, multiplicity and least witness. For exclusive branches maximize, adding counts on ties. For independent products convolve, adding rewards and multiplying counts. At fixed split of the total cardinality, composing the least masks is valid by disjointness. This is an application of [cached backtracking](https://arxiv.org/abs/1401.3458) and [algebraic model counting](https://arxiv.org/abs/1211.4475).

Static baselines use the same weighted caching with fixed order (incidence first or lexicographic) and binary branches without component factoring. These are ordered residual diagrams without full semantic reduction. All lexicographic trials reached caps. The four dynamic successes agree byte for byte with the second method below, and both completed static incidence trials agree as well. Full exhaustive tests on 160 random tiny graphs seed 11301 and a nine-vertex clique agree with direct closure. On the clique dynamic still uses 172 merges versus 164 static and has little state advantage.

## Removing common wide terms

Wide means at least ten digits. On all five pairs every wide term contains a common nonempty core. Solve the unrestricted baseline without wide terms. For each all-zero and all-one setting of the core also solve the restricted baseline and full objectives. Mix separately for each cardinality. Wide terms vanish outside the two restricted sets. By nonnegativity, the larger of baseline and restricted full optima is exact. For a baseline tie subtract all restricted baseline ties, then add the disjoint restricted full ties. The least baseline witness stays valid whenever baseline wins or ties by nonnegativity, even if counted from the restricted side. Sol frontier113 independently derived the count correction and gave two signed instances with identical summaries and different tie counts. The sign condition matters.

On 021 both the original dynamic run and the core method hit the 650000 retained term guard. Selectively caching ≤18 remaining bits then hit the 40000 state guard. Guard counters include the attempted item rejected before expansion. Counts of incidences are selected residual and pivot passes, not all instructions. Component setup and original ordering cost extra. No timing. Next exploit small boundaries inside the residual graph using elimination with cardinality polynomials.

Private 47e5dd96b54a3d92947a6ecb597840dc2498b267b0995fe217a8bc457dec7d5e, frozen whole87/moment88, CPython 3.13.12. From Slot bash "$E/replay.sh" for frontier113. Stages exercised separately, wrapper syntax checked. Evidence cbb1be2d7b0bb44c3e0f642f5ce3dfdac37a4cae7e9f8d6ad32b9cf8c6469656.

    021 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b d6036f206787580a4b0f6d8548b43e1579589ecf
    604 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
    513 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    615 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    402 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
