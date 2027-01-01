# Recover assignments through individual owners

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same hidden scanner, public inputs, unrestricted local computation and mandatory proof cover as direct218. Improve the leading expected competitive coefficient to

    1/4 + c²/12 = 0.273868471280 rounded up,   c=(√13−2)/3.

The additive error is O(√N). Compare direct218 at 0.280914 and the N/4 leading lower bound from closure212. [Adaptive active learning](https://arxiv.org/pdf/1003.3967) also uses observation-dependent selection to determine many labels. Here we separate two types of two-template assignments to handle a possible hidden third, without an adaptive submodularity condition.

## Procedure

Retain direct218's independent pilot of h=ceil(√N), one-template pilot branch, and ordinary strategy on three or more pilot templates. Assume two pilot templates A,B. The permutation is independent. First fork means their first divergent invocation. Every A/B target's actual leaf there is supplied by some fixed optimal owner. A paid proof including this state and stopped slice gives that target's label under the two-template hypothesis. It is correct for actual A/B rows regardless of the existence of C. A C row might never reach the fork, so do not propagate hypothetical implications while using these assignments.

Advance tentative rank k by ones. Force payment of all ranks through F(k)=floor(ck) and inspect rank k. Pay it if its label is unknown. If assigned by direct evidence, simulate the indicated template geometry on its public bytes. Pay if those hypothetical leaf disclosures at the fork would assign more than h currently unknown **targets**. Sol emphasized counting rows even if one key affects many. Each such payment assigns that many or triggers recovery. Hence there are O(N/h+1) extra probes. Once at most 3h unknown remain, pay those rows, solve for a cover of at most three based on the assignments and try it, once. If unsuccessful, or if the hypothesis fails or k reaches N, pay sequentially from the beginning until complete proof coverage or a third template appears. At any stage immediately switch on seeing a third template.

With C seen, restart at rank one under the three-template hypothesis, retaining all actual probes. Use the known-template implication closure of pair213. A determined row's entire hypothetical normalized disclosure follows from its template and bytes. To eliminate a rival use matching leaf evidence at the first divergence of candidate and rival, where both have identical invocation coordinates. Probe only undetermined rows. Once labels are fixed buy a minimum predicted cover up to size three. On failure finish by ordinary recovery. Every success requires a full authentic proof. Never probe a row twice, so m≥4 is harmless.

## Charges

All bounds below ignore O(h+N/h) explicit extras. For an A/B owner reached at rank a, either its leaf proofs are available or it was correctly assigned and skipped. At most h of its fork targets were still unknown at that moment. Set them aside. Across all true A/B owners at most 3h exceptions arise. Every other such target can be paid tentatively as an unknown only through its owner's rank. With no C all assignments thus finish by the last optimal rank M plus the small final trial. Even three owners with two actual templates cost at most M plus extras. For m=2 the same per-target cutoff max(a,F(M)) as direct218 gives U₂=1/4+∫s²/4.

For m=3 and a hidden C the fixed optimal set contains one owner of each type, at ranks a,b,d respectively. The expected number of C rows charged in full on this branch, without conditioning on its probability, is O(N/h) by the missed-type estimate in direct218. Only A/B targets remain. Write D(d) for the first k with F(k)≥d, capped at N. Tentative progress stops by D(d), and actual forced prefix payments prior to detecting C stop by rank d. Any ordinary recovery before detecting C also stops by d. After C is known, each target is assigned by the later rank of at most two fixed owners, one per rival. Indeed each owner itself is queried or correctly determined by its rank in the restarted scan. Its normalized disclosure then excludes the corresponding rival for the target. The proof protocol pays separately for the actual final cover.

* When the A/B fork owner is A or B, all ordinary, tentative, forced and restarted target payments are bounded in rank by max(a,b,d). The expected fraction is at most 3/4+O(1/N).
* When C owns the A/B fork leaf, one of the two owners needed after restart is C. Take the other rank e to be a or b, using either as an upper bound if C supplies both. A single cutoff max(D(d),e) now covers every stage. This does not presume the first discovered C was the optimal C. Restart charges use assignment by actual rank d, even if D was capped.

These cutoffs depend on fixed owners, independent of the permutation. Other targets' ranks are uniform excluding the owners. The worst leading ratio coefficient for m=3 is

    U₃=∫₀¹(1−x s(x))/3 dx,

since the tail for max(D(d),e) uses F(k)(k−1) favorable ordered pairs through rank k<N. As s≤x this also dominates 1/4. Finite rounding changes the coefficient by O(1/N). Taking s(x)=cx gives U₂=1/4+c²/12 and U₃=1/3−c/9. Weight U₂ by 2/(2+3c), U₃ by the complement and minimize the convex integrand pointwise. The equalizing c above is optimal for these two charges, without claiming a matching game lower bound.

## Checks

Python 3.13.12 test.py all. 1813132 rank and grid work units. Distinct owner ranks enumerated through N=37, finite sums through 65536, dual grid to denominator 1600. No measured performance or direct scanner tests. The proof uses independent priorities, charges exceptional targets by count and uses a genuine final cover check. Next investigate whether delaying direct assignments or selectively forcing catches C cheaply when it owns nearly all forks.
Evidence manifest SHA-256 80b6e63ddac19d5638f43e9baed94ea5c6303414a7bc5d43de88964990463764.
