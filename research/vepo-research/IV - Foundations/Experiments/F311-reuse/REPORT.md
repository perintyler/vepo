# The cost of reusing checks across conflict tests

Saved 6339210f3831f003e4fd45d176680a014b99f4c9b89aca1a7d691f149ea69025, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence e5976cece16e2a9a2bef96a5303651351f0ee2ae474a7870f2b8054029a234c9.

In the F309 graph setting with k≥1 omissions, independent full-support inputs and iid complete training rows, the worst case over all n≥2k and all graphs of maximum degree ≤Δ, Δ≥1, requires

    Θ(k log(2kΔ)/ε²)

histories to choose a batch with additive regret ε at confidence .9 for sufficiently small ε. With hyperedges of size at most w, the upper bound is O(k log(2kwΔ)/ε²). On graphs with open-neighborhood VC dimension d≥1 there is also an O(k d log(2k)/ε²) upper bound. For every fixed n one can separately take the finite-family upper bound from F304. The lower bound here varies n.

## A shortcut with one historical run

Let f indicate containment of a hyperedge. Write T=Σ p_i for expected active count. Risk of omitting U is the mean of D_U(X)=f(X∪U)−f(X∖U). Generate S by retaining each active vertex from an independent pilot row with probability α. Sol active311 supplied the following witness argument. S has independent inclusion probabilities αp_i. Deleting S from X changes a positive answer only if S hits a fixed witness edge in X, with probability ≤wα. For additions condition on Y=X∪S. For any i∈Y the conditional probability that i was missing from X is

    αp_i (1−p_i) / (p_i+αp_i(1−p_i)) ≤ α.

A fixed witness in Y is thus also present in X except with probability ≤wα. Together E D_S(X)≤2wα. The proof handles interactions among all omitted vertices, including omitted edges.

First, optimal k-omission risk is ≤min(1,16wk/T). For T≥4k take α=4k/T. With probability ≥1/2 there are ≥k marks by the multiplicative lower tail. Taking a k-subset only decreases ambiguity. Smaller T gives the trivial bound.

Second, use α=ε/(200w) only in the proof of this algorithm. When the pilot has ≥4k/α active vertices, return a uniform k-subset of those vertices. Conditional on such a pilot, thinning yields ≥k marks with probability ≥1/2 and a uniform k-subset of those marks is uniform among pilot actives. Hence expected risk times the branch indicator is at most 4wα. Markov gives unconditional bad-branch probability ≤.02. Otherwise minimize empirical risk on fresh histories. When T>8k/α, entering this latter branch has probability ≤exp(−T/8), so its analysis need only cover T≤1600wk/ε.

## Counting distinguishable actions

On m rows with total active count W, mark every active vertex and all vertices sharing an edge with any active vertex. At most (1+wΔ)W vertices are marked. The ambiguity trace of U is determined by whether U itself contains an edge and its intersection with the marked vertices. Indeed deleting only touches active inputs. Any newly completed edge in the union either lies inside U or meets the original row. There are at most 2(1+(1+wΔ)W)^k traces by encoding up to k selected vertices with a null symbol.

For graphs an alternative count uses neighborhoods. With no edge inside U, crossing edges depend only on the union of its k neighborhoods restricted to active vertices. Deletion depends on which actives are omitted. Thus by the Sauer–Shelah bound the trace count is at most

    2 (1+W)^k [e(1+W/d)]^(dk).

The equality choices cause no extra log d term since 1+W≤(1+W/d)^d. Compare [Eisenstat and Angluin on k-fold unions](https://www.davideisenstat.com/cv/EisenstatA07.pdf). Distinctive issues here are that observations are sets of many active vertices, and deleting vertices may destroy a positive witness.

Use F309's packing proof under any law Q. A t-separated family of M≥2 traces can be separated on m=ceil(4 log(2M)/t) rows with W≤4m T_Q. In the degree case substitute and absorb log(log(2M)/k) to obtain log M≤C k log(C k w Δ(1+T_Q)/t). In the graph VC case substitute W/d and absorb log(log(2M)/(kd)), obtaining log M≤C k d log(C k(1+T_Q)/t). These bounds apply also to the empirical law.

As in F307 and F309 the expected maximal absolute empirical deviation on risks ≤a is bounded by C(sqrt(a d_a/h)+d_a/h) with d_a given by the respective log packing bound at t=a, T_Q=T. The joint concavity argument in F309 applies unchanged. Set A=max(ε,min(1,16wk/T)). Then T≤1600wk/A for the branch requiring analysis, and optimal risk ≤A. In the degree case d_A≤C k log(C k w Δ/A), and in the graph VC case d_A≤C k d log(C k/A). Thus h a sufficiently large constant times the claimed bound controls all deviations on risks ≤min(1,4A) by ε/2, and on dyadic shells above 4A by half the shell lower endpoint, except with probability .06. Specifically apply Markov at the first scale then sum O(sqrt(d_A/(hA))+d_A/(hA)) over higher scales using the geometric series as in F309. Here A log(1/A) is bounded. The pilot failures leave confidence above .9.

## Matching lower bound and checks

F310 on k² disjoint edges gives Ω(k log(2k)/ε²) at degree one for k≥2. For k=1 a single edge suffices. F305's k blocks each of size 4m with m=2^a−1≥3 maximal under 4m≤Δ+1 give Ω(k log Δ/ε²) for large Δ. Their maximum, up to constants, is the required sum.

Run python3.13 -B subset.py to reproduce first.txt. SCALE.md records the prospectively reduced mask grid at n=5,w=2. The full draft offline.py is retained unused. Checked 376 labeled graphs and uniform hypergraphs with all row pairs by exact arithmetic, skew activation probabilities and thinning 1/8. Verified trace sufficiency and both witness inequalities. First pass 326464 units, reserve one further under 1600000. Inference unknown. Next test tightness in neighborhood VC dimension, which can be small even when the maximum degree is large.
