# A lead can be cheap even when a witnessed interaction is expensive

Binary words have n+1 positions. Known values at zero and all singletons are one. The all-ones value is supplied and differs from one. A certificate is a nonsingular two-by-two table for a cut into prefix and suffix. Its anchor row and column are zero on their respective sides. All four actual values must be available. Allow private randomization, fixed evaluator, bounded failure and **no false certificates**. Count only additional word evaluations.

For one wave with q queries, worst-case success optimized over algorithms lies between min(1,max(0,q−1)/n) and min(1,(q+1)/n). This holds for arbitrary functions and remains sharp up to these additive constants for the smaller family

    u(x)=∏_{i:x_i=x_(i+1)=1} c_i,      c_i positive rational.

For this family and fixed success probability 2/3, two waves suffice with O(log²(n+1)) probes, and three waves with Θ(log(n+1)) for growing n. A single wave can make a useful suggestion with polylogarithmically many evaluations if measurement of the proposed minor is deferred. The two-wave optimum remains open here.

## One wave

Use the mark sequence in F63 on the supplied word. Pick a uniformly shifted cyclic interval of min(n,q−1) edges for q≥1, and measure the unknown endpoints. Even if it wraps, outer endpoints are supplied so at most q measurements are needed. Any specific transition from agreement to disagreement is included with the stated probability. On observing such a transition use its adjacent prefix words with the appropriate singleton and anchor, giving a witnessed minor.

For the upper bound on success, hide a single factor 2 at a uniform edge. Only the corresponding cut works. A successful table requires a combined word with ones on both sides of the edge, plus both zero-padded projections. Group all observed nonsingleton words by their first one position j. There are at most q+1 words including all ones. For any cut after position i>j witnessed by a combined word in this group, its prefix projection is in the same group, with last one exactly i and strictly less than the maximum last-one position in the group. A group of size t thus accounts for at most t−1 such cuts, plus possibly i=j. Summing proves the bound for every realized query set. This counting argument from Sol find_cut uses measured entries. With arbitrary waves, each reply still carries at most one bit on this family, so 2^q≥2n/3 by averaging over that hidden edge.

## Randomized extraction

A query can realize any subset of one residue class of edge indices modulo three. Set both endpoints of every selected edge to one. Distinct selected edges leave an intervening zero. This turns the multiplicative word evaluator into arbitrary subset products within each class. Relate this to [single element recovery](https://arxiv.org/pdf/2007.06098). The extra obligation here is the measured rank certificate. Only equality against one is needed and no logarithms of rational outputs are computed.

Assign independent uniform integer keys in [0,2^b) to edges with b=ceil(log₂ n). In each class take nested pools of edges whose key is below 1,2,4,…,2^b. Some class has k>0 active edges (c_i≠1). One rate p satisfies 1/2<kp≤1. The probability of exactly one active edge is kp(1−p)^(k−1)≥1/8, including k=1. For k≥2 use (1−1/k)^(k−1)≥1/e. Constant independent repetitions suffice, or O(log(1/δ)) for failure δ.

In two waves query each pool and its b index-bit subpools in wave one. A pool with one active edge gives its exact binary identifier by testing which subproducts differ from one. In wave two evaluate adjacent pairs for suggested indices. Return only a verified nonunit factor, joined to the already known singleton and anchor evaluations.

For three waves query pool products only in wave one. If a pool isolates an active edge, the smallest nested pool with nonunit product also isolates one. Smaller subsets either have that edge alone active or no active edge. Query bit subpools of the selected pool of each class in wave two and verify in wave three. Cancellations elsewhere cannot invalidate this argument. Sol witness_price independently obtained both protocols and the information lower bound.

## Checks

Python 3.13.12, deterministic python3.13 -B verify.py. Counted 1487 batch-cut cases for n≤4 with ≤2 extra probes. Checked the isolation inequality through k=512. Used signed integer log-base-two exponents for product fixtures including exact cancellations. Across 123 cases each with seeds 64 through 69, each variant succeeded in 737 of 738 trials and on every case for at least one seed. This experiment shares the sampled pools and computations of the two variants. It checks witnesses and isolation logic, without simulating a distributed runtime. Worst-case bound follows from the proof. Arithmetic in CHARGES.md reserves 158320 units including margin. Manifest cee603b21318ad5b31d4cf9781815f0aadddc41a01f61a13571725810b8bb45a. No timings or inference cost estimate. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 0237b6694d21a32b1fd5195252ce8ed37a042e402c3f1ef24d8966f6ec0bc3ff, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Next remove the chain promise and test which restrictions on decomposition into teams make a witnessed interaction expensive.
