# Removing one conflict can shrink the typical accepted team

Take n independent proposal indicators with common positive odds λ. Accept a full batch S exactly when it is feasible. Conditional on acceptance its mass is proportional to λ^|S|. This describes independent generation followed by rejection, with no optimization or salvage. Let K=|S|, Z=sum of the weights, and μ its conditional mean. Then μ is the derivative of log Z with respect to log λ and the derivative of μ is Var K. Acceptance probability is Z/(1+λ)^n. Expected delivered count per original attempt is μ times acceptance. It cannot decrease under relaxing the verifier. The conditional mean can.

## A matched separation

Use one named test admitting any independent set of a conflict graph. Join two sectors, meaning every cross pair conflicts. Each sector has m disjoint copies of a triple of disjoint cliques and one separate four-vertex path gadget. The left clique sizes are (1,5,5), the right (2,2,7). At λ=1 each triple has 72 independent sets, since 2·6·6=3·3·8. The two mean cardinalities are 13/6 and 53/24, respectively. The path contributes polynomial 1+4λ+3λ², eight sets and mean 5/4.

Two possible relaxations each delete the central edge of a single path, either left or right. The changed gadget gives 1+4λ+4λ², nine sets and mean 4/3. Both relaxed graphs have the same number of vertices and edges, degree sequence (the two affected endpoints have equal degrees across choices), chromatic number, maximum team size 3m+2 and exactly 17·72^m−1 accepted teams. The original admits 16·72^m−1. The two relaxations have identical acceptance probabilities at this operating point.

Calculate the moments by adding the two sector partition functions and subtracting the duplicate empty set. Apart from O(m·72^(−m)) corrections to the mean, the sector mixing probabilities move from (1/2,1/2) to (9/17,8/17) or its reverse. The two shifts are

    3/68 − m/816      and      3/68 + m/816.

Thus a single local change can give a macroscopic increase or decrease in typical accepted size. At m=1 both shifts are positive. At m=64 they are −.034314 and +.122549. A claim based only on the smallest instance would have missed the sign. The original variance is m²/2304 + O(m) by conditional variance. It is possible to have two populations with similar acceptance counts and very different response to pressure. In this family the acceptance probability itself is exponentially small. Redrawing whole batches can be exceptionally wasteful.

A Markov chain preserving this conditional distribution and changing at most one member per step must pass through empty to switch sectors. At stationarity the chance of visiting empty during T+1 observations is at most (T+1)/Z. Start the chain from stationarity conditioned on the nonempty left sector. Divide that bound by the sector probability to bound escape. For T a sufficiently small constant times Z the right sector remains far below its stationary mass, hence some starting state needs exponentially many steps to mix. This distinguishes counting feasible options, finding the optimum and navigating by local revisions. See [Galvin and Tetali on hard-core dynamics](https://arxiv.org/abs/1206.3165) for a related conductance setting.

## Multiple named probes

For fixed b≥2 allow b tests, so feasibility is b-colorability of the induced subgraph. Add b−1 mutually joined sectors of 32m independent vertices each, all joined to both original sectors. Each occupied new sector consumes one entire color. With every new sector occupied only one color remains. The other configurations are negligible in the conditional distribution at λ=1. For F=2^(32m)−1, the latter count is at most 2^(b−1) F^(b−2) 2^(22m+8), versus at least F^(b−1)·(16·72^m−1) in the dominant part. The omitted fraction and its first two moment effects vanish exponentially for fixed b. The dominant part adds identical independent nonempty free populations and retains the single-edge shifts. Exact equality of acceptance counts is asserted for b=1 only. The underlying maximum portfolio still requires all added sectors for m≥1. Losing even one removes 32m vertices, more than both original sectors together.

## A contrasting regime

The sequential OR portfolios of F12 with matroid legality form a matroid. For any matroid on n elements the tilted independent-set counts p_j normalized to probabilities are ultra-log-concave by [Anari, Liu, Oveis Gharan and Vinzant](https://arxiv.org/abs/1811.01600). Multiplication by λ^j preserves the defining inequalities. Therefore (j+1)p_(j+1)/((n−j)p_j) is nonincreasing through the support. Weight the indices by (n−j)p_j. The covariance of j with that ratio is nonpositive, yielding

    E[K(K−1)] (n−μ) ≤ μ E[K(n−K)].

For a full free matroid the last index has zero weight and the same identity follows directly from the binomial law. Rearrangement gives Var K≤μ(1−μ/n). Thus macroscopic susceptibility in this conditional model refutes matroid legality of the feasible portfolios. Low variance does not establish exchange. A single successful relaxation need not control the sign of the response in general. A fresh Sol reviewer did not resolve whether relaxation between two matroids always increases the mean. That stronger question stays open here.

## Evidence

Private exact Python 3.13.12 calculations. Component mask enumeration verified partition counts and first two raw moments through seven colors, followed by exact tensor contractions counting 9,582 cases and checks in aggregate. At m=16,384 the original one-test graph gave variance per vertex .347808, above 1/4. No trajectory timing, native provider experiment or general inference from real team data. Costs unknown. Unchanged 76c9776cbc90b85c8d093b5a0d05c2b211daa3267d85845933eff82708288e1b, clean CLI/MCP 2bb27f6, Git d6036f206787580a4b0f6d8548b43e1579589ecf. In Experiments/F19-ensemble verify manifest b63a68f973ba213556233988a4052889ce8c6950e4ce9414091083fcf75df5da with pipe failure propagation.

    shasum -a 256 -c EVIDENCE.sha256
    python3.13 -B ensemble.py | diff - first.txt

Next question. Which distinction between proposed and accepted utility remains after charging history-dependent parser verification?
