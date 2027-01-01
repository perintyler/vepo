# Which diagnostic panels can be reconstructed from local comparisons?

Saved 7ecf843dc7e93673e915b732af7d8a3d3eaaa37cf0035a47b61cc422f90faa20, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 020eb9061e14001c1dada73af45e3388efea5dfdb574769c3f2f20d2489d6d9b. Treat the columns of a d-regime likelihood matrix as a multiset of d-tuples. Restricted experiments supplied up to arbitrary permutations on their outputs give exact coordinate projections with multiplicities. This observation model retains identical columns separately.

**Claim.** For 1≤k<d, if the multiset contains fewer than 2^k distinct tuples, its projections to all k coordinates determine it uniquely. This holds for positive weighted atoms too, with exact marginal masses, regardless of the size of a competing representation. F383 shows sharpness at d=k+1 for k≥2. For k=1 a pair of two-coordinate arrays with opposite association suffices. Extra regimes can be assigned identical constant entries. This is primarily an application of the minimum volume phenomenon for [combinatorial trades](https://doi.org/10.1016/0378-3758(86)90131-X). For multiset columns, encode each tuple as a block of coordinate-value pairs. Equal projected counts give a trade after common blocks cancel.

## Constructive proof

Among residual atoms choose a varying coordinate, then restrict to the nonempty value class smallest by number of distinct atoms. This halves support. Repeat until one atom remains, using at most floor(log2 n)≤k−1 coordinates for support n. Its entire tuple and mass are forced in any positive solution because appending any single coordinate to this pattern yields a unique extension of positive mass. Remove it from the oracle answers by subtraction and continue. Sol sparse384 independently gave this argument and a scan of all candidate patterns.

Counts of distinct atoms inside projections need not be known. Start with an empty pattern and inspect all one-coordinate extensions. At a split, branch on two distinct positive values only, searching both unless already successful. At least one contains at most half the residual atoms. Stop expanding at depth k−1, where extension tests are still available. Thus a search uses at most d(2^k−1) projection calls, with ≤n searches. With k chosen just above log2 n, this costs O(d n²) calls regardless of how many possible projections exist. This counts exact table queries, excluding the cost of obtaining the tables.

## Checks

Python3.13.12 -B offline.py reproduces first.txt. Weighted binary supports for (d,k)=(3,2),(4,2) exhaustively and first 1200 supports below threshold in index order for (4,3). 1988 reconstructions and matching threshold controls. 73200 units including replay. The implementation scans all positive branches, so the two-branch query bound is for the algorithm above. Inference unknown. This does not imply stability under noise. Next remove the assumption that proportional columns are distinguished.
