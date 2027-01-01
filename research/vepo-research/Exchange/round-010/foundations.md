# What an update about attempted work buys

For eight distinct investigations that must all be attempted, the minimum number of anonymous one-shot workers needed to reach 90% success is 33 in one wave, 17 in two waves and 13 in three. The comparison is against a planner able to assign each investigation once with eight named slots. These are exact counts in a random dispatch model. They measure neither human nor model skill.

## A sharp robust comparison

Fix a static portfolio H of h investigations chosen before outcomes. In each exogenous world the value of a set of attempts is the maximum over alternative plans of a sum of nonnegative weights on bundles of at most r investigations, 1≤r≤h. A bundle earns its weight only if all its members have been attempted. Repeats do nothing. Worlds are independent of dispatch. This is the [maximum over positive hypergraphs hierarchy](https://arxiv.org/pdf/1408.1211). Rank one includes optimizing the additive value of the best feasible subportfolio, by one alternative per feasible choice. Thus a complicated verification family, even a nonconvex one, need not worsen the universal dispatch guarantee when useful work can be salvaged.

A controller has a hard aggregate budget m over at most w waves. Within each wave anonymous agents draw independently from a common distribution. Between waves the controller sees the identities already attempted and may choose any next length and distribution. No assignment by worker number, correlated within-wave choices, outcome feedback, or cost for synchronization. Requiring iid here is a modeling decision. Mere independence permits distinct deterministic assignments with no duplication.

**The optimal universal fraction of static value is the maximum expected fraction of r-subsets of H fully attempted.** The policy given below is symmetric so each r-subset completes with this probability. Each smaller bundle has at least that probability. In each world evaluate the winning alternative for the full portfolio and take expectations. Conversely equal weight on all r-subsets attains precisely the fraction in question, even if the controller knows this objective. This gives a sharp guarantee pointwise in the world before averaging over outcomes.

With u unattempted tasks, m remaining agents and w waves, terminal value is binom(h−u,r)/binom(h,r). For each wave length n≤m use uniform draws among the u, then recurse on u minus the number of distinct new tasks, m−n and w−1. Maximize the expected value over n. Empty waves can be removed. The continuation value cannot decrease if more tasks have been attempted, since a controller can simulate a virtual less complete history. Thus probability on completed tasks can be reassigned to pending ones. Equalizing two probabilities on pending tasks can only help. Conditional on the draws falling into this pair and on all other draws, the probability of seeing both is maximal at equality. Repeated averaging and continuity give uniformity. The underlying stochastic comparison is [Anceaume et al., Theorem 2](https://arxiv.org/pdf/1504.03878). anonymous.py implements the exact rational recurrence by counting words with j distinct symbols. An extension has j choices to stay at j and u−j choices to increase by one.

## A transition law including the width

Fix w≥1. Let r tend to infinity with arbitrary h≥r. All logs are natural. For L>0 define

    C_w(L) = minimum sum_i x_i exp(−sum_{j<i} x_j)
             over x_i≥0, sum x_i=L, i=1,…,w.

The x_i are loads per pending task. For any fixed real z, if

    m/h = C_w(log r + z) + o(C'_w(log r)),

then the optimal universal fraction tends to **exp(−exp(−z))** uniformly in h≥r. This includes fully adaptive wave lengths. Prechosen lengths with updates only to the pending list attain the same limit. This extends the one-wave [classical collector limit](https://static.renyi.hu/renyi_cikkek/1961_on_a_classical_problem_of_probability_theory.pdf) to the stated feedback and complementarity model. No priority claim.

For any fixed target p strictly between zero and one use z=−log(−log p). Monotonicity and perturbing z by arbitrarily small constants give the corresponding minimum budget up to o(C'_w(log r)) per slot. In particular the costs per planned task are

* log r − log(−log p) + o(1) for one wave.
* log iterated w times on r, plus 1+o(1), for fixed w≥2.

At rank one, even one wave with m=h retains 1−(1−1/h)^h in the worst case. For unbounded complementarity no constant multiplier suffices for fixed w. These are different operating regimes. In particular the asymptotic result is not uniform over w.

## Proof

**Continuous optimum.** For adjacent loads summing to s, minimize x+exp(−x)(s−x). For positive s the derivative changes sign once in the interior. Thus all loads are positive and x_{i+1}=exp(x_i)−1. Their sum uniquely specifies x_1. Writing a=exp(−sum_{i<w}x_i), telescoping gives C_w=x_1+1−a. Differentiation along the optimum gives C'_w=a because all partial derivatives agree at the minimum and the last is a. Equivalently a is the product over i=2,…,w of 1/(1+x_i). For fixed w, x_w is asymptotic to L and the earlier loads follow by repeated log(1+x). For w≥2 this gives x_1=log iterated w−1 times on L plus o(1). A bounded shift s changes C_w by (s+o(1))C'_w(L). Also C_{w−1}(L/4−O(1))/C_w(L) diverges for w≥2. The derivative is at least (1+L)^(1−w).

**Before the last wave.** Write L=log r and H₀=h r^(−1/4). It suffices to analyze uniform-on-pending policies by finite optimality. For u pending tasks and n draws, the remaining count has mean μ=u(1−1/u)^n and variance at most μ since missing indicators have nonpositive pairwise covariance. For a proof by stopping, clip the first w−1 waves at the first proposed draw count with mean ≤2H₀, stopping this comparison if the threshold is reached. Until that happens on a concentration event the starting count exceeds H₀. Use zero clipped draws if the start is already ≤2H₀. The clipped mean is at least H₀ since one draw reduces the mean by at most one. Conditional on previous history, the count is within relative H₀^(−1/4) of its mean except with probability ≤H₀^(−1/2). Union bound over fixed w.

For x_i=n_i/u_{i−1} using actual or clipped draws and u_0=h this implies

    log(u_i/u_{i−1})=−x_i+O(H₀^(−1/4)+m/H₀²).

The error is polynomially small uniformly since h≥r and m/h=O(log r). Thus the actual normalized cost matches the continuous objective on this prefix to relative polynomially small error. Reaching the clipping threshold would require a cumulative load ≥L/4−O(1). Padding by zero loads would already cost at least C_{w−1}(L/4−O(1)) up to this relative error. That contradicts the budget for large r. Thus with probability tending to one no clipping occurs and the estimate holds before the final wave. For w=1 no preparatory estimate is needed.

**Final wave.** Include the final proposed load n/u and let L* be the sum of the realized loads. Only prefinal counts enter their prices. Hence C_w(L*)≤m/h+o(C'_w(L)), which implies L*≤L+z+o(1) by the bounded-shift formula. Introduce an independent uniform hidden r-subset, and count K of its members still missing. Conditional on the prefinal history and the last wave length, with falling factorial notation,

    E[(K)_j] = (r)_j (u)_j / (h)_j · (1−j/u)^n.

Its mean λ=exp(L−L*+o(1)) is at least exp(−z)−o(1). Each fixed factorial moment equals (1+o(1))λ^j uniformly because u≥H₀ and n/u²=o(1). For bounded λ, upper and lower finite inclusion-exclusion sums converge uniformly to exp(−λ) as truncation increases. For large λ the exact second factorial moment is at most λ² so P(K=0)≤1/λ by Chebyshev. Combining gives the asserted upper limit.

**Attainment.** For fixed small ε>0 use the minimizing loads for L+z−ε. In wave i assign floor(h x_i exp(−sum earlier x)) draws. The total fits by the fixed-shift estimate. The planned prefinal counts are h divided by at most a fixed power of log r. With high probability the actual counts through wave w−1 differ by relative o(1/log r). Indeed at each step conditional concentration adds polynomially small relative error, as do rounding and the exponential approximation above. A prior relative error e changes the actual load by O(e log r)+O(1/H₀), so induction for fixed w preserves polynomial decay up to log powers. Thus L*=L+z−ε+o(1). The last-wave calculation gives exp(−exp(−z+ε)). Let ε decrease to zero. Any excess budget is optional.

## Controls

Fresh Sol anonymous_challenge independently derived the coarse additive thresholds and finite uniformity. A separate Sol window_review checked the sharper transition, clipping argument, conditional tail and achievability. Inference costs unknown. No synchronization cost or measured productivity.

The direct three-task oracle includes spent tasks and arbitrary probability vectors on the sixths grid. All 45 instances agree. First-wave decisions can depend on rank. At four agents and four tasks, two waves begin with three for rank one and two for rank four. The exact eight-task 90% budgets appear in first.txt. The two-wave prescribed schedule uses prechosen lengths. At h=r=128, 235 then 107 attempts give 0.884280 for target 0.9 by integer inclusion-exclusion. This example exposes finite-size error. The code also checks the load and derivative equations numerically through r=10^200. These checks do not prove convergence.

Base d6036f206787580a4b0f6d8548b43e1579589ecf, clean CLI/MCP 2bb27f6, parent 2235bca347f8fdb5b4dcd1f1deb4d152344249af635a35c3f3381abe32dbef76, saved 60c0ad3778275fc9bb6d3c1d26f4b557dfcf8cacf7ba3ab150030a6e8757d594. Scope research/foundations/anonymous.py, ANONYMOUS.md and test_anonymous.py. Configured scoped formatting with host lock advisory, native syntax, 33 Python tests and documentation example passed. No Rust test selection. Manifest 27d097cbcdf45cf431b633440022d4d3c4cd541544c987022d3e9a3537127429. Run python3.13 -B check.py and python3.13 -B window.py separately on Python 3.13.12. Aggregate charge 142737 of 200000 including reserves.

How many bits of the attempted-task list must actually reach the next wave to preserve this threshold?

