# A fork breaks the chain theorem at exactly three waves

Place an independent arbitrary unary function at each node of a rooted tree. The root gets a singleton input, each other node gets its parent’s output. Every output alphabet has at least two states. Recover every actual output with deterministic batches of queries. Query costs are positive and may vary by node. The fixed comparison assigns one wave to each node and evaluates every still possible input in that wave. It charges the F162 interval minimum along the path from the root, once per node. The price is attained simultaneously by the provisional clamp maps of F162, because every ancestor pending at that wave can still produce every output in some completion.

## Two waves always suffice for equality with this comparison

Fix the first requests of any correct two-wave protocol. Construct replies in tree order. At node i write s for its input width, q for its number of distinct first requests and A for its possible input set after the first replies above it. Conditional on the sizes and coverage decisions along its strict ancestral path, A is a uniform a-element subset of the input alphabet. This is automatic at the root. If A is covered, choose the image of A to be a uniform subset of size min(a,output width) and assign a surjection onto it. If A is uncovered, any output is possible by changing the missing entry. Other replies are immaterial. Thus the conditional claim propagates. Siblings can be perfectly correlated.

A final batch must cover every missing input in A. Otherwise two completions give different required outputs. The expected total number of queries here, given the preceding history of sizes and coverage, is at least q+a−qa/s. Label the node wave one if covered and wave two otherwise. The static bound under these random labels charges s if covered and a otherwise, by the interval formula and the chosen maximal images. Coverage probability is at most q/s by sampling a uniform element of A. The expected static charge is therefore at most a+(s−a)q/s, exactly the preceding lower bound. Sum with costs, then compare to the cheapest static labeling. This proves necessity for arbitrary widths and prices. The one-wave case is immediate.

## Three waves separate

Sol fork_hedge proposed a binary tree consisting of a root r, a single child p, then two paths a_i,b_i,c_i for i=0,1 starting after p. Each query costs one except at p where it costs two. A single-input evaluation can be guaranteed by a fixed assignment only at a new strict wave record along its path. Otherwise both entries are charged. The root may go first. If p uses one query then at most one node on each subsequent path is a new record, for cost ≥1+2+2·5=13. If p uses both, at most two on each path are new records, for cost ≥1+4+2·4=13. Equality is possible.

Query r and both a_i(i). Next query p at r's output and both b_i at the two obtained values. If p returns j then on branch j only one query remains, to c_j. On the other branch request the second entries of a and b and both entries of c. The three batch costs are 3,4,5 for a total of 12. Independent unknown functions cause no prediction risk for the aggregate cost because exactly one of the two input guesses is right.

## Family and limiting saving

Use width m≥2, R−1 shared nodes costing m per query including the root, then m paths of length R with unit costs. On any path of 2R−1 nodes at least R−1 nodes cost m evaluations in a fixed assignment. Summing over the m paths counts shared prices exactly. The first R nodes can be wave records, attaining the minimum

    S = (2R−1)m + (R−1)m(m−1).

Compute the shared prefix sequentially. Concurrently each branch follows q distinct guessed starting labels through its first R−1 functions (1≤q<m). Use the q cyclic labels beginning with its branch number. Cache distinct table calls when trajectories meet. Exactly q branches include the true label. In the last wave each such branch needs just one more query. Each miss needs one extra query at the first stage plus full coverage of every later stage, reusing all prior calls. Branch totals are at most (R−1)q+1 on a hit, q+1+(R−1)m on a miss. Permutations attain these counts. Thus the worst cost is

    S − (R−2)q(m−q).

For even m and q=m/2 this saves a fraction tending to 1/4 as R,m grow. This is an achievable saving, with no upper bound asserted for unrestricted policies. At m=2,R=3 the family has a heavier root than Sol’s example, explaining 14 versus 13 for the static costs.

## Evidence and scope

Run python3.13 -B check.py and family.py. All 6561 assignments and 32768 binary input tables checked, including every realized path, with the family's algebra checked through R,m≤20. Counts 183560+44840 structural units. As recorded before execution, the exhaustive checker counts a whole batch and a path comparison as units. It inspects 655360 entry requests and realized outputs in addition to 52488 static node terms if counted individually. Inference costs unknown. Related [Steffan et al. on speculative value communication](https://www.eecg.toronto.edu/~steffan/papers/hpca02.pdf) study prediction and recovery. Here the coverage design guarantees savings under worst-case values without a learned prior.

Saved dc4d02d1284153268c2f5768305572ce478435e0832491535195fcb295d67627, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. No Slot edit. EVIDENCE.sha256 digest 00625ea5be8c8171ad9c9e1464f5a042950201e6d83c34f253edb26ad0abfe7d.

Next determine if a deeply branching tree can repeatedly exploit a shared unknown and exceed the quarter saving.
