# A sharp universal round penalty on partially ordered dependencies

Saved 6eefac09514e9cb968959b1a07c4f619721d382a69c93b0c411ff794a1ee0e42, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 0dad2a50b2bb842d0b24e68c26fb23d6a87e22914f42ddefd8391960ece0f96a.

P has m≥1 indices, width w. On arbitrary bits test presence of A_i=B_j=1 for i≥j as in F534. Let D_r be deterministic optimal worst site reads with r committed waves, D=m+w the fully adaptive optimum. Put t=2r−1. Then

    m + max(w, ceil(m/t)) ≤ D_r ≤ m + w + floor(m/t).

Hence the supremum of D_r/D over finite orders is exactly 1+1/t. Lower bounds come from F533–534 and chains approaching this ratio. The upper uses an entropy-optimal interval system and pays for sites that cross its cuts.

## Layered strategy

Any nondecreasing labeling by t layers defines P' by retaining only comparisons with strictly increasing label. With r waves one can achieve cost m+width(P'). Start at both ends, querying A on the live highest layer and B on the live lowest. Test direct conflicts. Remove the downset D of high marks and the upset E of low marks, requiring respectively that every B on D and A on E be checked for a change. Unknown forced sites go into the next batch alongside its layer queries. Remove the remaining sites of those two outer layers without more tests. For instance an unmarked high A can never need its B under a later strictly lower A, and any interaction within that layer is handled by D. No one in D can trigger an edge outside it as an A, and E is symmetric. The last central layer needs both endpoints on each live site, together with all pending checks.

Along a safe run each index incurs one test plus a second for members of its own high layer in D, its own low layer in E, or the final live layer. The sites with second tests are an antichain in P'. Within a wave, comparable opposite extremes among them would imply conflict. Across waves, a lower site below an earlier doubled high site would have been removed and dually for earlier low sites. A conflict may stop sooner and cannot cost more, since the final purchased batch can be answered with zeros instead. Conversely a maximum antichain attains this schedule's bound by marking its high-layer A and low-layer B on the prescribed waves and nothing else. No selected site at a later wave can be removed earlier. This gives the multi-wave extension of F535. Its monotonicity obstruction remains.

## Synchronizing layers

Choose positive lengths x_i maximizing ∑log x_i subject to ∑_{i∈C}x_i≤1 on every chain C. This is the graph entropy formulation for comparability graphs, see the [interval representation for sorting under partial information](https://arxiv.org/pdf/0911.0086). Strict feasibility and the optimum away from zero give nonnegative tight-chain multipliers λ_C with ∑_{C containing i} λ_C=1/x_i by stationarity. Thus ∑ λ_C=m. Start interval i after the longest total length of a strict predecessor chain. Comparable intervals are ordered and disjoint in their interiors. Label by the one of t equal bins containing the left endpoint.

For an antichain in P', its elements on each original chain start in a single bin. Remove the ones extending strictly past their own bin's right endpoint. They are an antichain in P, since comparable selected vertices start in the same bin and two crossing intervals overlap. At most w were removed. On each chain the remaining selected lengths sum to at most 1/t. Multiply by λ_C and sum. The remaining count is at most m/t. This proves the claim, including the integer rounding. The same proof with a fractional chain family of total mass M and throughput at i ≥1/x_i gives the computable substitute M/t+w.

For example add k sampled chains and one width-w chain partition. Count each sampled occurrence c_i. Put lengths 1/(c_i+1) divided by their maximum chain sum L. Give each sampled and partition chain mass L. This certifies M=(k+w)L. Repeatedly adding a longest chain with these reciprocal weights eventually gives M<m+1. Otherwise each step raises the sum of harmonic numbers H_{c_i} by at least (m+1)/(k+w), eventually exceeding its upper bound m(1+ln k). This finite argument does not promise fast convergence. One can also check the actual retained width after every proposal. Sol independently obtained a stronger two-label matching bound and the obstruction to naive chain alignment.

## Replay

Python3.13.12 -B ordered.py reproduces second.txt, 675951 units including the initial attempt and corrected replay. AMEND.md preserves the initial error of assuming numerical order was topological on the F535 instance. Sorting by principal ideal sizes and validating closure restored width five. On that example k=396 gave M≈12.03447, retained width six at three labels and five at seven labels. The search here is diagnostic, with the universal bound established separately. Inference unknown. Next build a finite planner with explicit comparison against the unrestricted lower bound.
