# Exactly 1,829,508,560 balanced choices at a hard floor

On the seven-file-frozen version of the relative17 Vepo edit family, this is the **largest possible number of distinct selections** with net nonblank growth at least 7,619 and each varying edit equally often off and on. Every member of the winning family gives a distinct source map. This closes the gap from joint31. It falsifies my prediction of a strict improvement over the previous 90 percent candidate while confirming the less-than-31-bit ceiling. At 75 percent a smaller dimension wins and coordination beyond logical equivalence increases the count.

|Floor|Raw independent underlying switches|SCC switches|Arbitrary balanced family|Winning controls|
|---|---:|---:|---:|---:|
|7619|743,889,216|1,829,508,560|1,829,508,560|32|
|6349|24,489,371,904|53,562,270,080|53,671,888,192|36|
|8381|177,360|258,752|258,752|19|

All three columns permit balanced subfamilies of the corresponding cubes. Counts are exact for masks. Every winning unrestricted family is injective in source bytes, hence attains the same upper bound even if byte duplicates are forbidden. These are exact results within a projected lexical and parser model. Seven out-of-scope paths stay byte-identical to the old image. No type-check, semantic, or repository-wide parser guarantee.

## Algorithm and proof

Use joint31's classification by monotone ternary labels 0,*,1 of implication SCCs. The connected components induced by varying labels on the cover graph are the controls. Every balanced selection is contained in such a cube. For that labeling its maximum size is the count of assignments with both their own and their componentwise complement's score at least the floor. This follows from balance29's centered-mass argument. Conversely the resulting band is balanced. Thus it suffices to optimize band cardinality over labels.

After propagating pins, the undirected cover graph consists of a 21-vertex tree and 21 isolates. Process rooted trees from leaves. A profile with root varying has a single open component with signed gain a, while a fixed root has none. Record s, the best closed score including fixed-on gains, and sorted nonnegative absolute gains w of k finished components. Its possible scores conditional on the open bit z are

    s + az − Σ_i w_i x_i.

Here x records losses from preferred closed positions. Check the direction of each implication at the join. Merge adjacent varying roots by adding open gains. When sealing an open component add max(0,a) to s and insert |a| in w. Other closed profiles combine by adding s and multiset union. A postorder induction shows these operations enumerate every legal labeling before pruning. Keep masks of the two endpoints for reconstruction.

At equal root label and k, discard B if A's sorted conditional score lists dominate B's pointwise for both settings of z. Indeed complementary rank pairs can be ordered in reverse, even in a tie. Match equal ranks, respecting reversal. Any later choices couple to the same outside scores since the only shared component is the open one. Both members of each previously successful pair still pass. This is an application of [quantile coupling](https://interacting.math.cnrs.fr/HT_book-1-7.pdf) with complement pairing and conditional scores. The argument uses a single score throughout.

A linear sufficient test couples equal loss vectors instead. It requires

    s_A − s_B ≥ max(0,a_B−a_A) + Σ_i max(0,w_Ai−w_Bi).

The right side is the maximum adverse differential over shared orientations and losses. Sol distribution_review independently checked this via the centered L1 difference. On these data the sufficient test retained only one profile per dimension in the unrestricted solve. The quantile variant tried full lists through dimension twelve on uncertain comparisons. It reached the identical final counts with more work. Evaluate surviving bands by subset-sum polynomials packed in k+1 bit lanes, since each coefficient is at most 2^k. The admissible loss interval is [sum(w)−(s−G),s−G]. Check dimension and mean before expansion.

## Measured work and limitation

The unrestricted simple solve used 1,250 child or root profile combinations, 1,333 dominance comparisons, 1,025 insertions including replacements and 38 final records. Its largest packed polynomial allowance used was 141,816 bits. A pairwise equal-loss-key control hit 3M comparisons. A stronger hash control retaining only the best maximum per identical loss vector and open gain hit the 50,000 insertion cap after 50,823 products. Neither produced a full count within caps. This is a difference in required representation and operations. No speedup factor inferred from failures. The prior exact mean solver alone sufficed to propose the 90 percent winner but could not certify its cardinality optimal.

Low width alone does not ensure small frontiers. A five-vertex tree has two predecessors pointing at a center which points at two successors. Give these respective gains (−1,−1), −1 and (2,2). Two controls require a fixed center and both leaves on one side varying. With center off, scores are 0,2,2,4. With center on they are 1,2,2,3. Scale disjoint copies by powers of two. At maximum dimension every copy must contribute two controls. All 2^m distributions have the same mean and distinct maxima, hence none quantile-dominates another. This strengthens the reviewer's chain example, where a third option could dominate both choices. The prototype retained 64 profiles for six copies. On 24 isolates it needed only 25 final records. There is no general tractability claim. The prototype assumes a small forest, recursive depth within Python's limit and one signed integer objective.

## Evidence

Git 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 → 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99, 376 hunks grouped in 76 bits, 41 changed paths. Inputs and native projection labels inherited from relative17 including fixture da08006f934a3142fb8e39acf010a07976e8f49ea3644d661212d9481cd6bcde. All 94, 105 and 70 local projections covered by the winning cubes respectively passed the applicable syntax or unchanged checks and per-file injectivity. The ordinary subset polynomial matched all index coefficients. Exact rank inversion and complementary reversal at an interior rank, three direct lexical compositions, scores 7706, 6778 and 8391. Seed 3201, 80 tiny systems, 33,284 ternary vectors, 8,373 explicit scores. Both pruning variants matched exhaustive band maxima. No native execution.

Private Delta 64b4c88e78323e676995e40c4ae9eacb1998afc7c04661ae808335d22894244e, Git base d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6. Python 3.13.12. Evidence manifest 0a817dbfe3a125f66898c9f271672e83503d522629a25a1df09f1bf62632b678. From the assigned Slot run bash "$HOME/repos/vepo-research/II - Possibility/Experiments/spectrum32/replay.sh" with adjacent controls and optionally the verified search14 cache. Commands exercised separately and replay syntax checked. Inference costs unknown.

Next extend conditional dominance to multiple separator components. Can optimal balanced cardinalities be certified on cyclic graphs with over a thousand raw edits?
