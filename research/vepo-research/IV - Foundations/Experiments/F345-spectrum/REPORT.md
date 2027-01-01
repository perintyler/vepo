# Exact history requirements across every binary quota

Saved 5ecf57e51508caa21844b267bed53d6b691fbe62a86ce7f9403e57858fec0bf6, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 58b005eb03680a2414a716016aef88525446347fd0f49705cdde72b5e2ce2ae3. Compare [Boolean evaluation](https://www.cs.umd.edu/~amol/DBGroup/RobustPrDB.html) and [stochastic spanning trees](https://arxiv.org/abs/2409.16119). The result concerns learning the inspection order and uses the representation of two-success policies by rooted spanning trees in F343. A training observation is a complete historical row, not a vector of independent edge weights.

## Statement

On n≥2 binary checks require more than r successes. A policy makes n−1 distinct adaptive inspections and loses one when the decision remains logically unresolved. Given N≥1 iid full historical rows from an arbitrary population with dependent bits, compare expected risk with the optimal policy knowing the law. Randomization and unlimited computation are allowed. By complementing inputs and output take r=min(original r,n−1−original r). Write

    C=C(n−1,r),   H=C(n−1,r−1),   L=n/(r+1)

using zero for out-of-range binomial coefficients. Up to absolute constant factors the minimax expected excess equals

    min(1, √(H/N) + min(1/L, √(C log(L)/(L N)))).

In particular the fine accuracy term changes from log(n)/n effective observations in its numerator at r=0 to order 2^n/√n near the center. This is a distribution-free expected-loss rate. It does not promise efficient search or justify execution on incomplete histories.

## Coarse upper bound

Every tree resolves H rank-r inputs and leaves C rank-(r+1) inputs unresolved by F344 or uniform transcript counting. Learn a tree maximizing the empirical mass of its H resolved lower inputs. By the histogram Euclidean bound F342 its expected shortfall from the best such tree is at most 2√(H/N).

Select a uniform index i in reserve. Simulate this tree with a zero substituted at i, including if the tree asks for i. Let j be its eventual omission. If j=i finish. Otherwise n−2 real checks have occurred. If at least r successes are already visible inspect j, else inspect i. When i is actually zero, a rank-r row suffers exactly the original loss and a rank-(r+1) row always resolves. Any extra error costs at most (r+1)/n by the probability i is active on either boundary layer. Sol reserve345 checked both branches. Outside those layers n−1 distinct probes always suffice. This gives the first term plus 1/L since the informed optimum must also pay its lower-layer loss. For r=0 one can simply omit a random index.

## Fine upper bound

For r=0, minimize empirical singleton frequency. True minimum ≤1/n, so Bernstein over n choices gives expected excess O(√(log n/(nN))+log n/N), sufficient when N≥n log n. Otherwise use the coarse plan. For r>n/3 F342's histogram bound suffices since L is bounded. Assume now 1≤r≤n/3. Then H and C/L are within absolute factors.

Specify a prefix strategy until r−1 successes or n−2 queries, whichever comes first. If the success target is not reached the last decision is immaterial. Otherwise on the remaining k≥2 inputs we have the two-success problem of F343. There are J=C(n−2,r−1) terminal prefixes reaching the target, counting the empty prefix when r=1. Write k_s for their remaining sizes. Then Σ_s(k_s−1)=C by partitioning unresolved upper inputs according to these prefixes. Also J is comparable to H and C/J=(n−1)/r. Hence Σ_s log k_s=O(H log L) by Jensen.

The log count of prefix strategies is O(H log L) as well. Sol prefix345 observed that at depth d≤n−3 with j≤r−2 successes there are C(d,j) answer prefixes and n−d choices. For each j these weights sum to W_j=C(n−2,j+1), and the weighted mean of n−d is 3+(n−3−j)/(j+2). By Jensen the log count is at most Σ W_j log(4n/(j+2)). As j decreases from r−2 the W_j shrink at least geometrically by factor 1/2 and the logarithm increases by at most a constant per step. This proves the assertion including the empty sum.

Split into independent training and validation halves for N≥2. For every prefix train its rooted spanning trees separately on rows reaching their respective nodes. For the particular prefix of the informed optimum, a node of reach probability q_s contributes at most O(√(q_s log k_s/N)) in expectation. Indeed F343 gives O(√(log k_s/(1+M))) conditional regret from M local observations, including zero with an arbitrary choice. For a binomial count with h trials, E[1/(1+M)]≤1/((h+1)q_s) by direct summation. The total follows by Cauchy-Schwarz and disjoint reaches. Validate all trained candidates on fresh rows. Bounded-loss concentration and the prefix count give another O(√(H log L/N)). Choose the better of the two proved rates from dimensions and sample size. One row is covered by trivial bounds or the coarse plan.

## Lower bound for learning which lower inputs to resolve

For r≥1 fix a prefix order. At each of its J terminal nodes identify two singleton continuations, with opposite hidden biases. A two-success subtree can exclude either singleton from ambiguity by choosing the root. There are H−J additional resolved rank-r inputs outside those nodes, fixed by the prefix since fewer than r−1 successes by depth n−2 precludes ambiguity on rank r. Give each such filler mass 1/(H+J), and the two candidates per node masses (1±η)/(H+J), independently swapping the signs by fair coins.

Every tree resolves only H lower inputs. Its unperturbed gain is at most H/(H+J) even if it bypasses the partition. The informed prefix policy attains that and gains ηJ/(H+J). By the two-point argument of F342 with η=min(1/2,√((H+J)/N)/8), even given all other signs the N-row total variation upon one flip is ≤1/4. The per-pair expected gain is at most one quarter of the optimum. Since J≥H/2 this gives Ω(min(1,√(H/N))).

## Lower bound for learning which upper inputs to risk

There are M=C(n,r+1)=LC upper inputs. Each loss set there has size C. The log number of such sets is at least a constant times C log L. For r=0 this is immediate. Otherwise use one fixed prefix and independently choose the unrooted tree in each suffix. Distinct trees change the upper loss set on that prefix. By Cayley and convexity,

    Σ_s (k_s−2) log k_s ≥ ½ Σ_s (k_s−1) log(k_s−1)
                        ≥ ½ C log(C/J) ≥ ½ C log L.

A ball of at most αC replacements in a C-set has size at most Σ_(d≤αC) C(C,d) C(M−C,d), whose log is at most αC log(O(L/α²)) for small α by the binomial bound (zero when αC<1). As L≥3/2, choose an absolute α so greedy packing retains log size Ω(C log L) with pairwise replacement distances Ω(C).

Pick a uniform packed set. Give its points probabilities (1−η)/M, and others (1+η/(L−1))/M. Its policy minimizes risk and every mistaken replacement costs at least η/M. Single-row relative entropy to uniform is at most the chi-square divergence η²/(L−1). Choose η=c min(1,√(LC log L/N)) for sufficiently small constant c. By Fano, nearest-set decoding fails with constant probability, hence Ω(C) expected replacements and Ω(min(1/L,√(C log L/(L N)))) expected regret. For bounded packing entropy, n is bounded, and the two-point version on distinct sets suffices. Combining the two lower bounds by their maximum gives the claimed sum up to constants.

## Checks

Python3.13 -B offline.py reproduces first.txt. Every quota and row through width eight, three test policies and every reserved index checked pointwise after averaging over the index. Prefix, suffix and packing arithmetic checked through width 43, direct small ball counts only when C≤5000. First pass 263593 units with one replay reserved. Inference unknown. Next ask whether one coarse action can preserve most decisions in broader classes of monotone gates, and how to implement the exact two-success optimizer on sparse histories.
