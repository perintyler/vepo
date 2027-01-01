# One order for a continuum of workloads

Sixteen retrospective Git pairs at private f69e747d4b71175e4f781082aefdd6ee54b651e73c3f05229e784a266b0d6baf in research/possibility/order_pairs.json. Same lexical group precedence and spelling-cache misses as atomic148. Weights uniform, client, capped log as in workload155. A mixture is one convex combination of the raw weights fixed over the whole order. Regret is the peak of this order less the best peak for that workload. No normalization, execution or frequency assumption. We minimize worst additive regret of a single deterministic order. Exact for all sixteen on the three discrete scenarios and fourteen on the whole simplex.

|Pair|Discrete optimum|All mixtures optimum|Best among 13 input orders on discrete|
|---|---:|---:|---:|
|126|5|open ≥5|6|
|604|2|2|2|
|021|2|2|2|
|192|6|6|6|
|216|1|open ≥1|1|
|Eleven others|0|0|0|

The eleven are 150,174,198,222,402,513,615,120,144,168,240. The forecast of at least twelve common optima failed. On eleven, reusing the uniform optimum always works. Thirteen inputs include three individually optimal orders and ten insertion orders, with repeats allowed. 126 required a fresh path. 216 prefers a log-optimal schedule over the held uniform choice which has regret eleven. All chosen schedules validated on original weighted file masks and reduced implications. Earlier integrity144 proved equivalent clauses. No new parsing.

Relative to [multiobjective network models](https://arxiv.org/pdf/1802.08637) and [minimax regret](https://www.numdam.org/item/RO_2011__45_2_101_0/), bottleneck regret permits scalar path DP. For three scenarios, label each ideal with the maximum of its three costs minus respective known optima. Minimize the largest label along a path by taking at each node the larger of its label and the smallest predecessor value. Checked seven graphs ≤150000 ideals, e.g. 126 used 8576 ideals and 51392 arcs, 216 used 77824 and 575488. A compact lower certificate elsewhere uses two sides of one crossing.

Fix a nonempty core. Some digit j comes last in the core. Its predecessor contains all others and the prerequisites of these and j. Exclude successors of j. Branch on remaining choices. Before j, every root whose old support touches the required bits and whose new support touches excluded bits or j must miss. After j, include j in required and drop it from excluded. At any partial assignment these give two lower vectors U,V via bitsets. If either has a component reaching the respective optimum plus target gap, the discrete lower bound holds throughout that branch. Close all branches for every possible j. This works on all four positive gaps except 216 which used the ideal DP.

For any candidate prefix vector Z and proposed regret d, suppose some convex combination of U,V dominates Z minus d componentwise. For every mixture the competing peak is at least the mixture applied to that combination, so the candidate prefix loses by at most d. For each nondominated Z independently intersect the three closed intervals of allowed coefficients exactly. Passing all branches proves a uniform upper bound on regret. The discrete lower remains valid. On 021 one core gave each result in 34 branch visits, after 1622852 root index probes per build, excluding independent peak proofs and finding cores. This does not count full orders or suggest runtime gains. Dependence on number of free bits is exponential in the worst case.

A common peak rank alone proves little. Sol mixture157's three-digit example in REVIEW.md uniquely wins at both endpoints with 10 and loses to 9 at midpoint. Next build exact separation over all paths for residual cases 126 and 216. CPython 3.13.12 from Slot bash "$E/replay.sh" for robust157. Stages run separately, wrapper syntax checked. Evidence 5731e72d3184097392cd24d70b0c0490e2899122e411efd06325381718c419a6.
