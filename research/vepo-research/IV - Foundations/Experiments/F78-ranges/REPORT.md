# Which missing counters preserve efficient investigation choice?

Job i returns a known collection of scalar counters c. Each reading has form a_ic·y+z_c over the rationals with free target y and one fixed unknown offset per counter. Budget k counts jobs. Let R(S) be the span of all differences a_ic−a_jc with both reporters in S. Its dimension counts identifiable linear target directions by offset cancellation. Maximize this dimension. Counts of directions do not measure numerical stability or the value of a particular direction.

## Structural certificate

View counters as hyperedges of jobs. A [support](https://arxiv.org/abs/1808.09729) is a graph on the jobs in which the reporters of each nonempty counter induce a connected graph. Restrict to a chosen subset S. Cover some pairs by packages P⊆S, joining two jobs when they occur together in any package. Then

    Σ_P R(P) = R(S) for every assignment of target rows

iff that co-occurrence graph supports the restricted hypergraph. Paths telescope within a counter. Conversely for a disconnected reporter set, give a unit target row to reporters in one component and zero to all others, with all other counters zero. The packages then reveal nothing about this target while S does.

## Algorithm

Enumerate candidate packages of size at most B, charging the full package size. Greedily add one with largest marginal dimension per unit charge in the sum of the package spaces. Stop before the first overrun or at zero remaining marginal. Dispatch the union. Its actual dimension can only improve on the sum-space score. Suppose an optimal k-set O has packages of total cost at most L satisfying the certificate. At current rank r their summed marginal gains are at least OPT−r by diminishing returns. Some package has density at least (OPT−r)/L. Spending c reduces the remaining gap by a factor at most 1−c/L whenever the gap is positive. The charged prefix has cost greater than k−B unless it already attains optimum. Thus for 2≤B≤k the fraction achieved is at least

    1 − exp(−(k−B)/L).

Handle zero optimum separately. The analysis needs a support on O only. The algorithm need not find it. Enumeration costs a polynomial for fixed B, with an exponent depending on B.

* If all counters are intervals in a common job order, every restriction has a path support. Cover consecutive jobs in chunks of B overlapping at one endpoint. Here L=k−1+ceil((k−1)/(B−1)).
* If every restriction has a planar support, use a planar r-division of the support on O. Augment to a triangulated simple plane graph on the same vertices for k≥3. The [Klein, Mozes and Sommer division theorem](https://arxiv.org/pdf/1208.2223) covers edges by O(k/r) regions with O(r) vertices and O(√r) boundary vertices each. Only boundary vertices need multiple charges, so B=O(r), L≤k+O(k/√r).
* More generally a support with at most Ck edges suffices for L≤2Ck by taking pairs. This yields a constant for large k even if no separator guarantee is known.

In the first two cases fix ε>0, take B sufficiently large that L≤(1+δ)k with δ small relative to ε for all sufficiently large k, and enumerate exact choices when k is below that constant threshold or B/δ. This gives at least 1−1/e−ε in polynomial time for fixed ε. Planarity of one graph on the full menu alone does not imply the restricted support premise. Ranges made from a common center plus each pair of leaves have a star support but require a clique after deleting the center.

## Two limits

Even if every counter appears in every job, [maximum k-cover](https://thibaut.horel.org/submodularity/papers/feige1998.pdf) is a special case. Job i represents a set. For each membership (i,e) make a counter seen by every job with row the e-th coordinate only at job i, and zero elsewhere. For any k≥2 the recovered rank equals the number of covered elements. Thus the limiting approximation threshold above cannot be raised by a fixed positive constant for deterministic polynomial time unless P=NP.

Allow arbitrary missing counters and just two reporters per counter. Take any simple graph with jobs as vertices. Each edge has its own counter, zero row at one endpoint and a distinct coordinate at the other. The score is exactly the induced edge count. Thus a general approximation would apply to [densest k-subgraph](https://arxiv.org/abs/1001.2891). This is a reduction, without asserting impossibility of a constant approximation. Short certificates for each coordinate alone do not give the support bound.

## Evidence

Sol range_audit independently used planar division and prefix density analysis. Python 3.13.12, seed 78, python3.13 -B verify.py then python3.13 -B upper.py. Exact binary ranks on 24 generated interval instances and 96 budget and package settings. Minimum fraction 6/11 on this small grid. First test used a weaker alternating bound, so the second checked the stronger order-five upper bound on the claimed exponential expression with exact fractions. Both passed. Exhausted subsets for six examples each of the two reductions and all 64 co-occurrence graphs against all 15 nonempty ranges on four jobs. Finite checks address the combinatorics, not asymptotic efficiency. Charged 66860 under 125000 plus unused 60000 reserve. Manifest 6eacca3fb7a5a6edb769b19f55d90734cf0cadcfbde16cb4e02dcacba026ddf0. No source change, timing or inference estimate. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 7e0f059064c524195011f10cbef00cbbd1d5a4321231bc38daf29e06caeee52a, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

What is the exact worst-case density of useful small packages relative to the entire target span?
