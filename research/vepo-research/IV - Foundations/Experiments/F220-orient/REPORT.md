# A calibration law for arbitrary bounded overlap

Let a finite family of experimental panels cover M≥2 candidate interactions. Each candidate can be observed by at most D panels. In each fresh trial select a single panel based on past trials. Use F219's observation law. Relative to a common null, under alternative i a trial likelihood is 1+ρ X_i when i is included and one otherwise. Under the null the panel's signs are fair and pairwise orthogonal. The marked sign has mean ρ in (0,1/2]. Conditional on panel choice and the past each trial has this same law. Require correct identification with probability at least 0.8 for every alternative. Write T for the optimal worst trial budget.

Assign each candidate to one containing panel and let b_j be its assigned counts. Then

    T = Θ_D( ρ^(−2) min sum_j log(1+b_j) ).

A constructive assignment within the stated degree-dependent guarantee needs only greedy packing at a few scales. In particular at D=2 the optimum has the order of a minimum sum of log loads on an orientation of a multigraph. The theorem covers all distributions of panel sizes, including hub and leaf geometries. It also values achieving a fixed fraction of F218 deployment gain when the calibration panels follow this law.

This is a [concave set covering objective](https://arxiv.org/abs/0802.2184). Applying [sequential testing](https://arxiv.org/abs/1212.1801) after a static assignment gives a natural upper bound. The substantive question here is whether a controller routing observations adaptively across overlaps can beat every such assignment by an unbounded factor. The proof controls this via a family of capped fractional packings. No priority claim.

## Upper bound

Given an assignment, sample each used panel O(log(1+b_j)/ρ²) times and retain the highest empirical mean among its assigned candidates. With a suitable constant, the one panel assigned the mark advances it with probability at least 0.9 by a union bound and concentration. Ignore cross-panel observations. Compare all retained candidates by fresh successive halving at cost O(number of used panels divided by ρ²) as in F219. This is absorbed by the displayed bound. No independence between candidates on a panel is needed.

## Why stopped likelihoods are needed

For x≥0 let φ(x) be the maximum sum W of nonnegative candidate weights w_i, subject to

    w_i≤exp(−x),   sum over i in panel j of w_i ≤ 1 for every j.

Consider any successful strategy. Under the null let H_u be the expected number of distinct panels visited at least u times. Thus sum over u≥1 of H_u≤T. For positive integer u use x=Dρ²u. For each i stop its likelihood product Z_i when any panel containing i first reaches u visits or at termination. A stopped product has at most Du informative factors. Under the null

    E Z_i = 1,    E Z_i² ≤ exp(x),    E Z_i Z_l = 1 for i≠l.

The second inequality follows by dividing the squared product by (1+ρ²) per informative step. The cross identity follows stepwise since both continuation decisions are predictable and fresh signs are orthogonal.

Split the event of a correct answer for i into success without a trigger and having a trigger. The first probabilities, weighted and summed, are at most sqrt(W). Indeed use the stopped likelihood at the terminal event and Cauchy-Schwarz on the disjoint null guess events, since sum w_i² E Z_i²≤W.

A trigger for i has a winning panel j. In its stopped likelihood integral enlarge the event that j wins to the event that j receives at least u visits. This latter event no longer names i. Sol panel_orientation emphasized why a mixture estimate on a hidden-label-dependent event alone would be invalid. Write w(j) for the total weight in j. Then

    E[(sum over i in j of w_i Z_i)²] ≤ w(j)² + w(j) ≤ 2 w(j).

Cauchy-Schwarz over panels and transcripts gives at most sqrt(2 D W H_u) for the weighted trigger contribution because sum w(j)≤D W. Consequently

    0.8 W ≤ sqrt(W) + sqrt(2 D W H_u).

For W above a universal constant this yields W≤O(D H_u).

## Integrating over thresholds

Two elementary lower bounds cover the end cases. The null-to-alternative divergence of a candidate is at most ρ² times its expected null observations. Except possibly one candidate the null probability of guessing it is at most one half. Binary data processing then gives φ(0)≤O(ρ²T) by weighting these inequalities with a maximizing packing and absorbing the possible exception using any one of the remaining candidates. In the forward direction the information per trial under a uniform prior is at most ρ², by comparison with the null. Fano and the two-point bound give log M≤O(ρ² T).

Thus

    φ(0) + integral from zero to infinity of φ(x) dx ≤ O(D² ρ² T).

Indeed the first interval of width Dρ² costs at most Dρ²φ(0). Use monotonicity and the preceding H_u estimate on following intervals while their left endpoint value exceeds the universal constant. The remaining integral is O(1+log M) since φ(x)≤M exp(−x).

## From packing to one permanent assignment

Use levels a=0,1,2,4,8,... through the last power of two no larger than log₂ M. At each level take a fresh greedy packing. Give a candidate weight 2^(−a) whenever all its panels have capacity left. Otherwise give zero. Capacities start at one and are multiples of this quantum. Denote the total by W_a≤φ(a log 2). There are at most D W_a full panels. Every candidate without an incident full panel received its entire quantum, so there are at most 2^a W_a such candidates.

Visit levels from small to large. Assign or reassign every candidate touching a full panel to one such panel, breaking ties arbitrarily. At level zero all candidates are assigned. In the final assignment at most D sum W_a panels are used. For any positive level a, the number with b_j≥2^a is at most

    D sum over levels l≥a of W_l + W_a.

Indeed count all panels full at a or any later level. A candidate finishing somewhere else had no full panel incident at level a, hence there are at most 2^a W_a such candidates altogether.

Charge one per used panel, then a more at each positive level with load at least 2^a. This covers log₂(1+b_j) since positive levels double. The total is at most D W_0 + (3D+1) sum over positive levels of a W_a, by the geometric series. The intervals from a log(2)/2 through a log(2) are disjoint apart from endpoints and each contributes at least half a log(2) times W_a to the integral. Combining proves the claimed approximation and theorem, with the proof giving an O(D³) factor in the lower comparison. No uniformity for large D is claimed. In F219 with all b-subsets available the best assignment can lose a logarithmic factor.

## Tests

Run python3.13 -B multi.py. Enumerate every assignment on each nonempty simple graph through five vertices, compare objective costs and verify multiscale loads. The largest observed greedy-to-optimal ratio was about 1.2925. Further examples include stars, square grids and triples through 16384 candidates. Run mixture.py for a five-cycle with an adaptive controller at ρ=1/2. Enumerate all null sign paths through eight trials for three separate stopping thresholds. Check the guess and trigger bounds, panel enlargement and weighted second moments with exact arithmetic. 59825+196608 guarded orientations, structural cases and histories. Inference unknown.

Saved 19f0090be5daaf58b917eb91697d2c9c783e87e356389758a47f6d293295d869, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 6a09aa98959209652a15e2388ba0230c28c34dabf371074024fbf33a640a4e24.

Next implement the deterministic assignment and validate the statistical costs on controlled delivery streams. Investigate whether a sparse portfolio of calibration panels can substitute for free repacking.
