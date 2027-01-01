# How many checks can a team safely leave out?

Saved 6339210f3831f003e4fd45d176680a014b99f4c9b89aca1a7d691f149ea69025, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence e629874ae1a1c82707eef09daa393b36bd4bde22aa8c82eb4a646af3966010b9.

Fix a known hypergraph on n candidate inputs. A conflict exists iff some edge is fully active. We want to omit as many inputs as possible in one run while keeping the probability of needing further checks ≤ε. An ambiguous answer still requires verification. Probability is over a fresh run, confidence is over calibration and pilot data. The certificate controls absolute ambiguity. It gives no approximation ratio to optimal omission count.

## Safety under dependence within rows

Obtain L≥1 orders of distinct inputs, possibly partial, independent of h validation rows. The latter must be complete iid draws from the target population. For each order consider all initial segments as omissions. Let r be the largest integer ≥−1 with Pr[Bin(h,ε)≤r]≤α/L. Use the largest segment per order having ≤r ambiguous validation rows, defaulting to the empty segment. Select the longest across orders.

Conditional on all orders, risk and empirical ambiguity count both increase weakly along each chain. Accepting any unsafe prefix implies acceptance of its first prefix with true risk above ε. This event has probability at most α/L by binomial monotonicity. Hence, with probability ≥1−α, every accepted prefix is safe. This is the nested calibration principle of [Bates et al.](https://people.eecs.berkeley.edu/~angelopoulos/publications/downloads/rcps.pdf) applied to exact decision ambiguity. No price per budget is needed.

For each complete row compute its first ambiguous prefix length. Give each input its 1-based rank in the omission order and rank infinity if absent. On a positive row take the maximum over fully active edges of the minimum rank of each edge's members. Every positive witness must be broken. On a negative row take the minimum over edges of the maximum rank of their inactive members. One edge must become possible. Empty extrema use infinity for an impossible event. This costs one incidence pass per order and row. Histogram these onset lengths to recover the full curve. Costs O(L(n+h·incidences)) with constant-time bit access and nonempty edges and at least one edge. The empty graph and empty edge are constant decisions.

## What is gained under independent activations?

Let T be the expected number active, w≥1 the maximum positive witness size. Use L=ceil(log₂(3/δ)) independent pilot rows, each with its active vertices uniformly ordered by independent randomness. Put α=δ/3, h≥8 log(3L/δ)/ε. Then with probability ≥1−δ the chosen prefix is safe and has size at least floor(εT/(512w)). No knowledge of T is needed.

Write t for that integer and assume t≥1. Consider retaining pilot actives independently at rate β=ε/(128w). The mean marked count is ≥4t, so marks number at least t with probability ≥1−exp(−9/8). By the F311 two-witness argument expected ambiguity of omitting all marks is ≤2wβ=ε/64. Thus the chance of having ≥t marks and risk ≤ε/8 exceeds 1/2. A uniform t-subset of the marks can only lower risk and, conditional on a pilot and sufficient marks, is a uniform t-subset of the pilot actives. Equivalently one may first choose a random ordering then draw a binomial count and use that initial segment. Consequently a pilot supplies a prefix of size t with risk ≤ε/8 with probability ≥1/2. The chance all fail is ≤δ/3.

The validation cutoff includes floor(hε/2) by the multiplicative binomial lower tail. For the first good size-t prefix, selected in analysis using just pilot data and population risks, the probability of more than hε/2 ambiguities is ≤exp(−hε/8) by the exponential moment at log 2. This costs ≤δ/3. The three events prove the result. The dependence on ε is linear in inverse tolerance because the objective here is an absolute upper limit. Even a zero-count observation needs (1−ε)^h≤α for a deterministic single-chain exact binomial test to certify a nonempty prefix.

## Counterexample and tests

Sol risk313 supplied an order-reuse counterexample. With OR of two singletons and one uniformly active vertex per row, each omission has ambiguity 1/2. For h=5, ε=.49 and α=.05 zero observed ambiguities passes. Choosing an unseen vertex to omit first after calibration makes both unanimous sequences fail coverage, probability 1/16. Each fixed order only fails on 1/32. Include both orders with the stated correction and neither passes at five rows.

Python3.13 -B offline.py reproduces first.txt. All hypergraphs on three inputs without empty edges and all simple graphs on four, every complete assignment, permutation and prefix. 147456 onset comparisons, exact counterexample through nine rows and rational cutoff checks through 1000. First pass 155178 structural units, reserve one further replay under 1600000. Inference unknown. Next implement and check partial orders of omissions on compiled conflict sets.
