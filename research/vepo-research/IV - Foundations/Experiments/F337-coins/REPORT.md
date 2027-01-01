# When observations replace private coins

Saved d4a703757f3aac59aebddf74e71a62ffeb5b401cce518184cb838af18731d756, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence ba63fb16701413634c503a8d82212ed82889ac54348166cdc3543f678a80dd03. Compare [randomized decision trees](https://theory.cs.princeton.edu/complexity/dectreechap.pdf) and [extracting randomness from inputs](https://pages.cs.wisc.edu/~jkinne/research/KvMS_full_manuscript.pdf). Here ask when the identical minimax regret against every compatible workload is attainable with a deterministic decision tree, using structured counts instead of independent auxiliary random bits.

Use F336 with k≥2 missing maximal tables, m≥1 uniform maximal tables only, threshold above r. Suppose d=0, so the optimum is C(1−1/k) in edge units 2^(1−n). Put a_j=C(m,r−j), exterior binomial coefficients zero. For each 1≤j<k,

    k divides j(a_(j−1)+a_j) is necessary,
    k divides   a_(j−1)+a_j  for all j is sufficient.

These criteria coincide for prime k. The sums are C(m+1,r−j+1). Thus even when individual layer counts cannot split uniformly, adjacent totals may suffice.

## One-rank perturbation

Represent a planner by the expected divergence g(X) at special pattern X, outgoing minus incoming unresolved special edges counted across ordinary assignments. Against negative set N in the F336 sign representation its excess over uniform is −Σ_(X∈N)g(X). Its symmetrization has the same expected layer counts. F336 necessity gives u=c, hence every ordinary assignment at every relevant rank contributes its full capacity. For each distinguished special axis i, put N equal to all patterns lacking i. A fixed omission i resolves with probability one under the corresponding law. The average regret over these k axes is exactly C(1−1/k) since each unresolved edge is counted once in the average improvement. Every optimal planner must therefore tie on every such axis.

Now choose another axis h and a pattern Z disjoint from i,h. Swap membership of Z∪{h} and Z∪{i} in N. The informed planner still achieves zero risk. Query all special checks except i and h, ordinarily query h next, but query i if the previous special pattern equals Z. Inspect all ordinary checks. On that one square the two disjoint edges now follow h, and elsewhere they still follow i. Every possible unresolved edge starts negative and ends positive. The original planner cannot have greater regret here than at the axis law. Starting instead from axis h and switching the same two patterns yields the reverse comparison. Thus g agrees at every adjacent pair in each fixed-cardinality layer, hence is constant there. This argument allows arbitrary interleaving and randomization.

Counting signed contributions then gives, for |X|=j,

    g(X)=((k−j)a_j−j a_(j−1))/k.

For a deterministic tree these are integers, proving necessity. Conversely it suffices to realize this divergence, since costs then agree with uniform special omission on the entire uncertainty set.

## Construction

Inspect all ordinary bits first. For each cohort of a_j ordinary patterns with r−j successes, choose how many patterns omit each special coordinate. At j=0 take any k counts differing by at most one with total a_0. For j>0 subtract each preceding count from the common integer (a_(j−1)+a_j)/k. The resulting counts sum to a_j and differ by at most one, ensuring nonnegativity. Assign accordingly in any fixed order within cohorts. Outside the relevant range use arbitrary special omission. At X the outgoing count is a_j minus the total j-cohort assignments to coordinates in X. Incoming count is the total preceding assignments to X. Subtraction gives exactly the required g, including extreme layers.

At k=2,m=1,r=1, observing the ordinary bit and omitting opposite special indices for its two values is enough even though both counts are odd. At k=3,m=1,r=1 no deterministic tree attains 1/4. Sol coins337 predicted 3/8, confirmed by enumeration. The statement concerns worst-case regret, and does not assume these observations are independent of the special pattern.

## Checks

Python3.13 -B offline.py reproduces first.txt. Across three parameter pairs with total width ≤4, enumerate all distinct deterministic cost vectors and sign laws for each threshold. Check terminal switches through six special bits and the two arithmetic tests and constructive recurrence through k=14,m=44. 114800 units per pass with one replay reserved. Inference unknown. The first unresolved composite case k=4,m=3,r=3 has a=(1,3,3,1). At j=2 the necessary divisibility holds but 4 does not divide 6. Determine whether adaptive inspection within the special block closes this gap. Positive d is outside this result.
