# Relaxing and separating the dominant support

Work on the mandatory predecessor subsequence M of project133. Ignore the peak to obtain a valid cumulative lower bound. For each old term with residual support A in M, summed cost is its weight times |M|+1 minus first position (with weight applying to the whole expression). Each new reward whose support B lies inside M subtracts weight times |M|+1 minus last position. Replace a first position by mean minus (|A|−1)/2, or a last position by mean plus (|B|−1)/2. Both substitutions yield lower bounds, exact on contiguous supports. The transformed cost uses unary weights plus a constant, integrated with the remaining exact terms. This is a discrete spacing bound related to [spreading metrics](https://cris.tau.ac.il/en/publications/divide-and-conquer-approximation-algorithms-via-spreading-metrics-2/). Sol span134 proved that for arbitrary convex coefficients sorted descending, the sharp one-sided correction is the dot product with 0,1,2,... by rearrangement. Shared endpoints may prevent simultaneous tightness.

Pick contiguous supports of size at least ten in the insertion witness. Solve transformed problems exactly by area131 principal partition followed by subset DP on each segment. All arithmetic uses integer scaling by a common multiple. 48 tiny exhaustions (13401) verified DP and pointwise lower bounds on whole orders.

|Pair|Mandatory witness|All terms relaxed|Large contiguous terms relaxed|Largest block for latter|
|---|---:|---:|---:|---:|
|402|27010|26960|27010|3|
|513|23537|23040|23531|3|
|604|38137|36976|37978|10|
|615|32315|31513|32293|6|
|021|161530|157001|cap|43|

Thus 402 has a proved optimal mandatory subsequence. These large-contiguous bounds improve the project133 mandatory components on four pairs. The 604 run used 1118 table states, 15627 updates and 266231 closure arc scans. Shrinking strict supersets of the heaviest support by dropping that support gives a valid but much weaker relaxation. No claim that any relaxed minimizer itself attains the peak.

For the heaviest old support C restricted to M, define O=M minus C. Move the first misplaced outside digit b ahead of the r preceding C digits. The first changed prefix increases by at most f({b})−w where w is a lower bound on the first C marginal even after O. The raw multiplicity used in third.log is valid here only by the separate guard.log checks of that marginal. At each later changed prefix, replace an additional C digit j by b. The increase is bounded by max over c in C of Δ_b({c}) minus Δ_j(M minus j). Sum positive parts over all j to bound arbitrary runs. Repetition gives an optimum with O first when the bound is nonpositive for each b. This worked on 402 and 021, worst upper differences −349 and −6. The other three need a stronger test. Next telescope the increments and solve the residuals of the split problems exactly.

Private cdfa4edd1ee8c94cce8c69b2a26990f98805c1b24fa6a9b64a47c9fa0f59a55d, frozen graphs and plans as area131. CPython 3.13.12, from Slot bash "$E/replay.sh" for span134. Stages exercised separately and wrapper syntax checked. Evidence acb7a4ef333861c572f231c56924b6edcba6127e6127e19a7301d3b48cdbd745. No timing claims.
