# One missing check separates formulas from graphs

Saved 226a25bdc50cd3d3324efbb737c0a55dc8075d9d0307abd355b1df0e48065e96, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence c1c0ee2229b2f45556efe274594903836143c32546efa39e19eb8cab3474d57c.

For fixed confidence .9, n≥2 and sufficiently small ε, the minimax number of iid full historical runs needed to choose one omission with additive regret ε is Θ(1/ε²) for known read-once AND/OR rules on independent full support bits. F304 gave the lower bound including a padding construction for every n. F305 needs Θ(log n/ε²) in the worst case for a conflict graph. This separates two representations by information needed before buying checks. A particular read-once rule may be easier. Each run still supplies n bits.

## Select candidates without the probabilities

Risk when omitting i is exactly the probability that flipping i changes the answer. Flatten consecutive like gates and suppress unary gates. Each gate has at least two children. Let N be the number of bottom gates, those having only leaves as children. For h≥1 histories take L=min(N,ceil(h^(3/2))) arbitrary bottom gates. When L=N consider all leaves. Otherwise take every leaf of these gates and, for each gate, one arbitrary leaf in a sibling subtree. Return a candidate of smallest empirical risk.

For any selected bottom gate v with parent, write p for the probability it is neutral to its parent, q=1−p, and I for the probability the root depends on v's output when its other inputs are fixed. Let r be the smallest true candidate risk. The sibling representative has risk ≤p, hence p≥r. Since the gates alternate, q is the probability all the children of v are neutral to v. For any child j its risk is I times the product of the other children's neutral probabilities. Multiplying two distinct child bounds gives r²≤I² q. Thus I²pq≥r³. This quantity is the variance of the conditional expectation of the output given v, by independence and monotonicity. The v outputs are independent, so these centered conditional expectations are mutually orthogonal projections of the centered root bit and their variances sum to at most 1/4. Hence r≤(4L)^(−1/3). For a lone root gate use r≤1. When L<N the cost of restricting candidates is at most 1/√h.

## Statistical complexity

The candidates admit at most 2L ordered lists when L=N, by covering internal gates by root-to-bottom paths, allocating a pendant leaf to just one path through its parent and splitting by parent gate type in increasing depth. When truncated use at most 2L lists consisting of each bottom gate and separate sibling singletons, deduplicating. On each row pivotal leaves in each list form an interval. Sol path306 supplied the first-blocker proof. The first gate on the path with an absorbing off-path child blocks all deeper inputs. Above it, only leaves whose parent type passes that constant bit as neutral can be pivotal, forming a prefix in that type. At the blocking gate only a unique absorbing child can contribute a pivotal leaf of the other type. With no blocker the last output passes through. Thus each list has total successive variation in probability of symmetric difference at most two, by averaging rowwise changes.

Here are details to avoid a spurious logarithmic price. Use a=min(1,2L^(−1/3)), so r≤a and a≥1/√h. For each list of events, put consecutive indices into bins by the cumulative sum of successive symmetric difference probabilities divided by t, rounded down. At most 1+2/t bins per list. In each bin the event of any disagreement among members has probability ≤t by a union bound. These are population bins used only in the proof.

First for all events of probability ≤min(4a,1), restrict lists to these events and use nested bins of widths t_j=a·2^(−j) down to the first t_J≤1/h. Choose a representative in each nonempty bin. At level zero its variance is ≤4a. At j>0 the indicator difference between a representative and its parent representative has variance ≤2t_j. Include also the final-bin disagreement indicators with variance ≤t_J. By Bernstein and union bound, with probability ≥.96 every such empirical mean deviates from its expectation by at most

    C [sqrt(t_j D_j / h) + D_j / h],    D_j = log(1000 L/t_j) + 2j

for an absolute C, by counting ≤6L/t_j bins per level and bounding centered summands by two. Telescope through the representatives. Residual absolute deviation from the finest representative is bounded by empirical plus population disagreement mass. The resulting uniform bound is at most

    C' [sqrt(a log(1000 L/a)/h) + log²(2h)/h] ≤ C'' / √h.

Indeed the square-root terms sum geometrically with a sqrt(1+j) factor, L≤2h^(3/2), J≤1+log₂h and a log(1000 L/a) is bounded. The last inequality uses bounded log²(2h)/√h.

Exclude events of probability >4a by binning the full lists at width a/4 and taking the intersection of events per bin. Any bin containing such an event has intersection mass >3a. A multiplicative lower tail bounds the chance that any such intersection has empirical mass ≤2a by O((L/a) exp(−c ha)). The true minimizer has empirical mass ≤2a except with probability exp(−c' ha) by an upper tail. These errors sum to ≤.04 for sufficiently large h since ha≥√h. For smaller h increase the absolute constant in the regret bound. Therefore empirical minimization costs O(1/√h) with confidence ≥.9. This is a direct localized empirical process argument in the spirit of [Bartlett, Bousquet and Mendelson](https://arxiv.org/abs/math/0508275). The structural ingredients here are the path order, variance budget and deterministic truncation.

## Finite tests

Python3.13 -B offline.py reproduces first.txt. All flattened ordered alternating trees with 2 through 7 leaves, every assignment for every root-to-bottom path and both sublists, exact marginal probabilities (i+1)/8 for zero-based i. Checked projected variance and cubic bound at every bottom-gate prefix where the gate has a parent. First pass 674192 units, reserve one further replay within 1500000. Inference unknown. Multiple omissions can jointly change a decision even when none is individually pivotal. The next question is whether the separation persists then.
