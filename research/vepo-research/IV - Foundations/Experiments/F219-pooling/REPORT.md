# The capacity to regroup surviving candidates

One marked interaction among M≥2 candidates persists across independent calibration trials as in F218. A trial selects an allowed panel based on previous trials and returns fresh observations of all its candidates. Panels are fixed before those observations. A candidate has a sign with mean zero except the marked one, whose mean is ρ in (0,1/2]. Relative to the null law, a trial's likelihood ratio under candidate i is 1+ρ X_i if included, one otherwise. Signs under the null are fair and pairwise orthogonal. This includes independent signs and products over distinct k-subsets of a larger uniformly sampled provider set. Only the specified observation law and available panels are assumed. No computational learning of a general joint law is claimed.

Aim for correctness probability at least 0.8 for every location. This also prices earning 80 percent of the extra oracle reward when deploying under F218's model, by its policy-to-guess equivalence. Calibration panels can be wider than deployment campaigns.

## Three designs

For M=b² candidates the following designs have identical maximum throughput b and fractional covering number b. Trial complexity differs.

| Allowed follow-up | Optimal trials |
| --- | --- |
| Any b candidates | Θ(b/ρ²) |
| One of b fixed disjoint groups | Θ(b log b / ρ²) |
| One whole row or column of a b by b grid | Θ(b log b / ρ²) |

Grid overlaps alone do not recover the ability to regroup candidates. These bounds count trial depth with one panel per trial. They are compatible with distinct k-provider interactions by using disjoint provider sets and controlling the selectable groups of sets.

## Free regrouping within regions

More generally partition locations into regions of sizes m_j with within-region capacity 1≤b_j≤m_j. A trial takes any b_j in just one chosen region. The exact order is

    ρ^(−2) sum_j (m_j/b_j + log m_j).

For the upper bound process each region, retaining one representative. If the region contains the marked candidate, require it to advance with probability at least 0.9. There is no requirement in other regions. With more than b_j survivors split into panels and use fresh averages over ceil(C(s+1)/ρ²) trials per panel at halving stage s starting at zero. Keep the best ceiling half. Failure at a stage is bounded by the probability the mark scores below ρ/2 plus the probability that at least half the survivors are nulls scoring that high. By Hoeffding and Markov this sums to at most 3 exp(−C(s+1)/8). Independence inside one panel is unnecessary. The panel counts until this stops are O(m_j/(2^s b_j)), giving total O(m_j/(b_j ρ²)). When the remaining set fits in one panel, finish by simultaneous means and a union bound in O(log(2 b_j)/ρ²). Finally apply the same halving procedure with capacity one to the representatives, costing O(number of regions divided by ρ²). Sol repack independently provided the within-region procedure. Compare [sequential thresholding](https://arxiv.org/abs/1212.1801) and [best-arm selection](https://www.jmlr.org/papers/v5/mannor04b.html).

For the lower bound under the null, all but at most one candidate have guess probability ≤1/2. Each of these candidates must be observed Ω(1/ρ²) times in expectation under the null, by binary data processing and the divergence bound of F218. Weight by reciprocal capacity in that region. The one exception can cost at most one in the sum, which is absorbed by a constant since M≥2 and either there is one region or the sum is at least two. This gives the first term.

For the second term fix any region of sufficiently large size m. Stop its likelihoods at t=floor(log m/(4ρ²)) visits to the region or at termination, whichever comes first. For each i there, write Z_i for the stopped product of its likelihood ratios. Under the null they have mean one and E[Z_i Z_l]=1 for i≠l, by conditional orthogonality at each trial. Also E[Z_i²]≤(1+ρ²)^t≤m^(1/4) by normalizing the squared likelihood by (1+ρ²) per informative observation. Hence the uniform regional mixture differs in event probabilities up to that stop from the null by at most m^(−3/8), by Cauchy-Schwarz. The average probability of guessing correctly without reaching t visits is at most m^(−3/8) as well, by Cauchy-Schwarz on Z_i and the disjoint guess events. Success therefore requires a constant null probability of reaching t visits. Sum expected null visits over regions. Small regions are paid by the first term.

## A grid needs logarithmically many revisits

The upper bound ignores columns and uses the partition. For the converse put t=floor(log b/(8ρ²)) for sufficiently large b. For each candidate i separately, stop its product at the first time its row or column is visited t times or at termination. Under the null its second moment is at most (1+ρ²)^(2t)≤b^(1/4). Distinct products still have joint expectation one, even for different stopping times. At each step each factor either stays fixed or is multiplied by a fresh likelihood and these choices are predictable. Thus for any one line the average of the b stopped likelihoods is within b^(−3/8) of one in mean absolute deviation.

For a marked candidate call the first of its two incident lines to reach t the winner. On average over its b candidates, the probability a particular line wins is at most the null probability of that line reaching t plus b^(−3/8). Indeed use each candidate's stopped likelihood on its own winning event, enlarge the event under the null integral to the common line-reaching event and use the line mixture bound. The probability of a correct guess without a winner, averaged over all locations, is at most b^(1/8)/b by the disjoint-guess argument. Summing the winning probabilities over lines and dividing by b bounds average success by

    T/(bt) + 2 b^(−3/8) + b^(−7/8)

for T total trials. This proves the lower bound. Small b is covered by the ordinary count bound.

Even the relaxation assigning nonnegative loads to panels and demanding at least log₂(1+|U|) total load on panels intersecting each nonempty candidate set U misses this factor. Unit loads on every line work since U touching r rows and c columns has size at most rc and 1+rc≤2^(r+c). Their sum is only 2b.

## Checks

Run python3.13 -B test.py. Check the relaxation on every grid subset through side four. For an adaptive controller on a two by two grid, enumerate every null outcome sequence through selected horizons up to eight at ρ=1/2, with individual stops when a row or column reaches two visits. Check the stopped line mixture second moments against the bound for at most three informative visits. 135966 counted cases, excluding local event operations. Inference unknown.

Saved 19f0090be5daaf58b917eb91697d2c9c783e87e356389758a47f6d293295d869, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 2752a15cc48b42ce73c4e49ac1781e13e3d6114654274120bafc3f817d094b1e.

Next characterize arbitrary overlapping designs. Can choosing one home panel per candidate and paying logarithmically in each assigned count approximate every bounded-frequency adaptive scheme?
