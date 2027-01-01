2026-12-19 20:22:01 UTC

# Independent paper challenge

The proposed distribution gives an Ω(√M) lower bound under arbitrary interleaving. There is a screening strategy that preserves approximately half of the U opportunities without risking H. The proof uses a shortage event where the offline U demand exceeds that supply.

## Accounting

Say a group is selected when both portal-leaf rows are used as productive packed seeds. A live connector reply at a portal before its packed seed makes selection impossible. In a connected group, selection spends at least one extra file, since the productive forest has at least two components. Thus the counts A of selected H groups and D of selected U groups satisfy A+D≤s. Selection in Z requires no extra files.

Let N and T be the total counts of H and U. The offline savings over the zero-extra optimum are 2 min(N,s)+min(T,(s−N)₊). By the merge curve the marginal savings are 2 in H, 1 in U and zero in Z. The live savings of a controller are at most 2A+D. Indeed one discounted seed in a connected group contributes at most its baseline mark, and the ordinary forest weight is bounded by the group's maximum spanning forest weight. Two discounted seeds put the portals in separate productive components, requiring deletion of an edge of the unique complete path. Its weight is 2 in H and 3 in U, leaving at most 2 or 1 from the extra seed's discount of 4. In Z the zero-extra optimum already includes both seed discounts.

Write R for realized regret. On N≥s, R≥D. On N<s, R≥min(T,s−N)−D. Also N−A≤(N−s)₊+R, since each missed H up to the offline H count frees at most one file for a U of value 1. In particular E[N−A]≤O(√M)+E[R].

## Screening and a local coupling

Fix a controller tape. For analysis reveal the full local mask at the first of three events in a group. These are selection, permanent loss of selection, and the first observed dead cheap side. The controller still runs with its original information. Call a group unresolved until the additional revelation. These histories include all replies to date and factor into local mask constraints even under adaptive interleaving. Each next action is determined by the original history and the fixed tape. Each exposure and mask revelation is a local observation given that action.

A selected U resolved by a cheap dead reply falls into two cases. If it was the first cheap probe, the count is bounded above by a binomial variable of mean √M/2. One deferred-sampling construction attaches an independent fair bit to each U and uses it to decide whether the first cheap side queried is dead if that probe occurs before resolution. A mask revealed before any such probe can use the bit to assign its orientation uniformly at revelation instead. The selected count in this first case is at most the total number of these U bits with the dead outcome.

If the first cheap probe was live and the second cheap probe is dead before selection, couple that U to H while holding other masks and the tape fixed. The first cheap side must belong to the already seeded portal. Any previously queried medium side is live, and at most one can have been queried, since both would have reached the remaining portal. Give the H mask the same medium replies by placing its medium dead side away from any previous medium probe. Its first cheap side is live, its second is live, and the second reply permanently destroys selection. The histories agree up to the choice of that query even when interleaved. For each fixed outside instance and tape, a U witness implies a losing H orientation with conditional probability at least 1/2 under H. Summing gives an expected count in this second case of at most (2 Pr(U)/Pr(H)) E[N−A], hence O(1)+O(E[R]/√M).

The first case explains a genuine partial screen. A first cheap probe from the seeded portal can identify a non-H by a dead reply without risking selection. On a live first cheap reply, probe medium from the seeded portal and probe the opposite side only if the first medium reply is live. In H and Z this medium screen never exposes the unseeded portal. In U it loses selection. This can preserve roughly half the U supply for later without losing H to screening.

## Early and late unresolved selections

For all sufficiently large M, an unresolved group has H posterior bounded away from both zero and one by absolute constants, and U posterior at most C/√M for an absolute C. Indeed cheap observations are empty or one live side. Medium observations can include at most one live side, since a connected medium path queried on both sides would have resolved the group through selection or loss. Every such positive-probability unresolved transcript permits at least one H orientation and one Z orientation. Those orientations have absolute probabilities bounded below. For Z the two orientations are independent, so simultaneous cheap and medium constraints do not obstruct compatibility. The posterior factors across unresolved groups, conditional on the entire augmented history.

Fix ε>0. At the first time at most εM groups remain unresolved, the conditional expectation of the number of U among them is at most Cε√M. This bounds the expected count of later U selections made while unresolved. A selection is counted as early if the group is unresolved immediately before its selection query and more than εM groups are then unresolved.

Let μ be the conditional mean of N in the augmented filtration. It is a martingale, starts at M/2, and has terminal variance M/4. The probability that it ever deviates by more than K√M is at most 1/(4K²) by the maximal inequality. Since T has second moment O(M), the expected number of selections on this exceptional event is at most O(√M/K) when counting only U selections.

At an early U selection the selected group's H indicator is revealed as zero. Conditional on that post-query history, at least εM−1 unresolved H indicators remain independent with parameters bounded away from zero and one. Their variance is Θε(M). At any such history with |μ−M/2|≤K√M, the conditional probability of N≥s is bounded below by a constant δ(ε,K)>0 for sufficiently large M. The uniform bound follows from the Berry–Esseen inequality for independent Bernoulli variables, since the standardized threshold is bounded above and the error is Oε(M⁻¹ᐟ²). Sum this conditional probability bound over early U selections satisfying the mean bound. On N≥s all selected U count against regret. Therefore
     
    E[R] ≥ δ(ε,K) (E[early selected U] − O(√M/K)).

This use of the posterior only requires the mean bound at the selection history. The maximal inequality bounds how many selections are removed by that filter.

## Shortage forces early selections

The event s−N≥0.8√M has probability bounded below by a positive constant by the binomial central limit theorem. Its intersection with T≥0.9√M and first-case screened supply at most 0.6√M also has probability bounded below, since both count bounds hold with probability tending to one. On the intersection, the offline comparison gives R≥0.8√M−D. First-case screened supply contributes at most 0.6√M to D there. The second-case coupling and late bound therefore imply, for an absolute a>0,

    E[early selected U] ≥ a√M − E[R] − O(1) − O(E[R]/√M) − Cε√M.

Choose ε small enough that Cε<a/4 and then K large enough that the exceptional contribution is below a√M/4. Together the two inequalities give E[R]=Ω(√M), with constants uniform in the tape and controller. Averaging over tapes and then taking a worst fixed mask gives the randomized minimax lower bound. The proof concerns the stated gadget distribution and lower bound only.

Resource record. Paper analysis. Inference cost unknown.
