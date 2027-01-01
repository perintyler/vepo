# Sharp amplification of errors in otherwise uniform verification histories

Saved 5ecf57e51508caa21844b267bed53d6b691fbe62a86ce7f9403e57858fec0bf6, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 1539ed0c2640bdfb10fe5f7048c9a9ed0a2c92173706b70b031416d9325ca001.

Take m ordinary checks y and one special bit z. For each ordinary omission suppose its population view is within ε total variation of uniform. No bound on the special omission. Require more than r=floor(m/2) successes for acceptance. Write p=C(m,r)/2^m. The F339 policy mixes omitting z and omitting a designated ordinary check with equal probability. Regret is excess unresolved probability over an informed adaptive policy, after m distinct inspections. At ε=0 worst regret equals p/2.

For sufficiently large m and 0≤ε≤log(m)/m, the worst regret of this plan is

    p/2 + Θ(ε √m / log m).

This refutes the proposed linear amplification and the dimension-free alternative. Constants are absolute. This result concerns fixed planner robustness. An optimal planner designed around a tolerance band is a separate question.

## Upper bound

Write χ(y)=(−1)^(|y|−r). Under the uniform measure let f_z(y)=χ(y)(density(y,z)−1). Averaging the density across ordinary coordinate i corresponds to multiplying the difference of f across i by χ/2 and adding one. Hence E_y|f_z(y)−f_z(y flipped at i)|≤8ε for each i,z. Sol tv340 independently obtained O(√m ε) by successive coordinate averages of a three-layer test. To save the logarithm we need a sharper L1 estimate.

For any real cube function f whose individual mean absolute flip differences are ≤δ, we have

    E|f−Ef| = O(mδ/log m).

Here is a derivation from [Talagrand's influence bound, Theorem 1.1](https://eclass.uoa.gr/modules/document/file.php/MATH654/04.%20%CE%98%CE%AD%CE%BC%CE%B1%CF%84%CE%B1%20%CE%B3%CE%B9%CE%B1%20%CE%95%CF%81%CE%B3%CE%B1%CF%83%CE%AF%CE%B5%CF%82/Russo.pdf). This is a proof of the estimate used here, without a priority claim. At level t use the indicator of f>t. Write p_t for its measure and I_i(t) for its flip probability. Then ∫I_i≤δ and E|f−Ef|≤2∫p_t(1−p_t)dt by an independent copy. When all influences ≤m^−1/4, Talagrand gives p_t(1−p_t)≤O(Σ_i I_i(t)/log m). To use the monotone version, sort each pair along each coordinate successively. This preserves size, preserves earlier monotonicity by pointwise min and max, and never increases any influence since sorting two binary pairs can only reduce their Hamming distance.

Partition levels into O(m^1/4) bins by p_t of width at most m^−1/4/4. In any bin containing an exceptional level choose its large coordinate i. By nesting the indicators at two levels differ on at most the bin width in measure, hence their i-influences differ by at most twice the width. Throughout that bin I_i≥m^−1/4/2. Its length is at most 2δ m^1/4. The exceptional contribution is O(δ√m). This proves the estimate.

Transfer the bound to each layer within distance one of r. Let b_j be the mean of |f−Ef| on layer j. Coupling adjacent layers by adding a random missing bit gives |b_j−b_(j+1)| at most the mean absolute edge difference there. The weighted average of the latter with weights C(m−1,j)/2^(m−1) is at most δ. In the window |j−r|≤√m+1 these weights are Ω(1/√m) by the central binomial estimate and adjacent ratios. Thus all b_j in that window differ by O(δ√m). Since the window has constant uniform probability, each is O(mδ/log m). Multiplying by the layer probability gives O(δ√m/log m) per central layer.

Replace f_z by its mean clipped to [−1,1]. Clipping costs at most 2ε pointwise on the constant because |E f_z|≤2P(Z=z)≤1+2ε using any known view. The resulting density gives a feasible exactly uniform-view law. Every possible unresolved event lies on ordinary layers r−1,r,r+1. Hence all policy risks change by O(ε√m/log m), also their minimum. Apply the exact bound.

## Lower bound

Start with density 1+χ and replace it by

    1 + χ(y) (1−λ z F(y)),     0≤λ≤1.

Use b=floor((m−1)/w) disjoint groups of w ordinary bits, excluding the designated ordinary omission. F is one if any group is all ones. Choose the smallest positive w with b 2^−w≤1/32. For large m, w=Θ(log m), b 2^−w bounded below by a positive constant by minimality. The spare independent bit guarantees normalization and an exactly uniform view upon omitting it. Each used view's TV is λ times the corresponding flip probability of F divided by eight, at most λ 2^(1−w)/8. Choose λ=min(1, ε·2^(w+2)), of order min(1,εm/log m).

On the ordinary middle layer let f be the fraction with F=1 and g the fraction having one full group and no other group with all its first w−1 bits active. Then 2g−f is bounded below by a positive constant. Indeed, put q=C(m−w,r−w)/C(m,r)=2^−w(1+o(1)) by multiplying w ratios since w²/m tends to zero. A union bound gives f≤bq. Given one full group, another group's first w−1 bits are all active with probability at most 2^(1−w) by sampling without replacement. Thus g≥bq(1−(b−1)2^(1−w)).

Omitting the special bit costs 2p−λpf/2. The fixed ordinary omission costs p. An informed policy inspects z and every group prefix. If z=1 and exactly one prefix is active, leave that group's final bit uninspected. Otherwise omit the spare. Complete all remaining probes. On the first event each unresolved edge that gains from the perturbation has F=1 at its middle endpoint and F=0 at the neighbor. There are g C(m,r) such edges. Other unresolved edges have unchanged mass. Thus informed cost is at most p−λpg/2. Excess over nominal regret is at least λp(2g−f)/4 as required.

## Checks

Python3.13 -B offline.py reproduces first.txt. Direct enumeration at (m,w)=(9,3),(11,3),(13,4), λ=1, checks normalization, every TV, last-edge pairing and all three policy costs. These small groups test the mechanism without imposing the asymptotic choice of w. Excess above nominal against this informed competitor was 3/512, 9/1024 and 27/8192. First pass 198144 units, reserve one replay inside 1800000. Inference unknown. Next ask whether robust planning can remove the loss without more data.
