# Knowing the executed branches strictly improves reuse forecasts

For fixed maximum leaf multiplicity K≥2, observe the exact ordered branch paths from b already-paid uniform executions. Include the sizes of both child populations at each visited split. The minimax relative error at confidence 3/4 for the expected one-more novelty, worst over b and hidden binary trees, is

    Θ_K(T^−min(1/2, 2/(K+1))).

Here T is the number of named histories. No additional executions are used. By receipt40 (frozen b7d1433ae17967d11d6d58bc2e0a1a96b13fc35af840f808bebacbf94f8c8739) the corresponding worst-case rate for arbitrary hidden partitions, even with full membership lists of every observed class, is Θ_K(T^−1/K). For K>2 the exponent improves. Both the tree structure and the evidence differ across models. The lower bound does not assume access to unexecuted code. In particular an observed sibling's size reveals neither its children nor whether it is terminal. With all of the tree exposed the answer is computable without sampling. With fixed bit queries over the whole cube the theorem applies along powers of two T and K. For a general K in that special model round K down to the nearest feasible power of two.

## Pay for observed splits

Let r_s=(1−s/T)^b, q=r_1, F(s)=s r_s and S=TM=Σ_leaves F(s). As in verified Round 16 Foundations (manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02), M is the expected increment to distinct outcomes over iid histories. Count paths as the outcomes. This is an unconditional expectation including randomness of the previous b executions. The remaining fraction for a specified log is available directly from the observed terminal masses. Ignore tests with only one reachable outcome. For T>2K, b=0 return one. At 1≤b<T average r_s using each sampled terminal size with repetitions. This has variance ≤b K²/(4T²) from the range bound bK/T. Its mean M≥(1−K/T)^T is bounded below for fixed K.

For b≥T assign every internal node v of size s=a+c gain g_v=F(a)+F(c)−F(s)≥0. This is the change to the forecast if that prefix is refined one step. Root plus all gains telescope to S. A split is observed iff at least one agent visited it. With I_v its hit indicator, estimate S by

    F(T) + Σ_touched g_v / (1−r_s).

Weight each touched node once, even if many paths reach it. This uses [Horvitz–Thompson sampling](https://www.tandfonline.com/doi/abs/10.1080/01621459.1952.10483446) on the internal nodes. The new part here is the choice of nonnegative split increments as the population and its interaction with a laminar observation tree. No general priority claim.

The estimator is unbiased. For disjoint nodes the covariance of the hit indicators is nonpositive because the probability of missing both is ≤ the product of their miss probabilities. For an ancestor v and descendant w, I_v I_w=I_w. The covariance after division by inclusion probabilities is exactly r_s/(1−r_s), also the diagonal variance. All gains in v's subtree, including v, sum to at most s q by telescoping. Since r_s≤q^s, q≤1/e and s≥2, we have s q^s≤2q². Thus variance is at most

    2 Σ_v g_v (s q) r_s/(1−r_s) ≤ 5 q³ S.

The factor two charges both orders of nested pairs. This covariance and telescoping lemma is a short Lean candidate.

## The late regime needs no tuning

Set q*=T^(−1/(K+1)). Above this threshold, b=O(T log T), hence r_K≥c_K q^K from log(r_K/q^K)=O_K(b/T²). So S≥c_K T q^K. Chebyshev gives relative error O_K(T^−1/2 q^((3−K)/2)). If K≤3 this is O_K(T^−1/2). Otherwise evaluate at q*.

Below the threshold, if qS≥1/4 the variance gives O(q²) relative error. If qS<1/4, any missed internal node implies an unvisited internal node with two terminal children. For such a bottom split of size a+c its miss probability is at most q r_a≤q F(a). These chosen terminal children are distinct, so by a union bound all internal nodes are touched except with probability ≤qS. On that event the estimate's relative upward error is ≤q²/(1−q²) by the same gain sum. This argument uses S in the analysis only. An isolated tree of two leaves has zero split-estimator variance for b>0 even when many leaves go unobserved, since its only split is always seen.

## Matching hidden family

Use a public binary routing tree into disjoint blocks. At each designated pair a hidden fair bit chooses whether to ask one final distinguishing test. Reveal exact paths, indices and sizes of both branches at visited decisions. Neither child sizes of ancestors nor the sampled indices depend on a missed pair's bit. Give fixed local labels. Conditional on the transcript the remaining split count is binomial with parameters U,1/2 where U is the number of unvisited designated pairs. Each additional split increases S by 2(q−r_2). Variance of U is at most its mean by disjointness.

At b=T use Θ(T) pairs. With probability tending to one U=Ω(T), so the maximum posterior point mass is O(1/√T) by the central binomial bound. Since S≤T, any relative interval of sufficiently small constant times 1/√T covers at most that constant times O(√T) plus one atoms. Even a randomized forecast fails for some tree. For K>3 instead choose b nearest the value giving q=q*. Use ceil(8/q²) pairs with deterministic size-K leaves filling the remainder, plus at most one smaller leaf. E U→8 because r_2/q²→1. With probability exceeding 3/4 at least one fair bit remains. Every posterior atom then has mass ≤1/2. Meanwhile S≤T q^K+O_K(q/q²)=O_K(1/q). The spacing is Θ(q). At sufficiently small constant times q² relative error, only one atom can be covered, so average success is <3/4. Thus some fixed deterministic tree gives the required lower bound. On a whole Boolean cube route to K-blocks by fixed prefixes and refine designated blocks by fixed address bits to expose pairs. Keep just one optional pair per refined block. The extra deterministic leaves cost O_K(q) per block and the bounds persist. Sol's independent paper review confirms the two regimes and specifies the information restriction.

## Evidence and cost

Run python3.13 -B gains.py | diff - first.txt with Python 3.13.12. Exact touched-set dynamics for six trees, including chains and uniform leaves, at every b from T through 3T matched direct covariance summation, the variance bound and the all-internal-hit bound. At b=T relative mean squared error for the split versus terminal-inclusion estimator with census switch was 0.01048 versus 0.03594 on the chain and 0.03487 versus 0.07552 on the mixed tree. These finite improvements do not prove pointwise dominance. Three hidden-pair posterior counts matched exact binomial coefficients. Twelve floating size illustrations, including K where the late bound is weaker, are separate from exact checks. Charged 93642 states and events. No executions or timing of native software.

Reference Vepo 9c40f99c0bd4bd31382e8218e1ef8c3ec1d4a9fce45ec2f0304d853c66ef5704, order30. For binary coordinates chosen from a uniform whole cube, previously unfixed tests halve the surviving mass. General menus can require exact path counting, which is additional work. With masses supplied, a trie on observed paths requires work proportional to total reported tests plus arithmetic on distinct nodes and memory for their shared prefixes. Rational powers can themselves have O(b log T) bits. An exact Vepo implementation must separately price obtaining the masses, pruning impossible outcomes and recovering independence after trace loss. A next question is whether the forecast survives a sublinear memory restriction or coarsening the path to an unordered terminal certificate.
Evidence manifest SHA-256 cef1b1b41066c4e8574ea90eef3d9c8e5cfa5e49c56af4cc714ac8b0798a75e8.
