# Pairwise interpolation theorem for a common window length

There are m known chains with N actions in total, m≤w≤N. Each action occurs once. Every w consecutive actions must meet every chain. Given exact prefix counts at any collection of ranks, include zero and the terminal lengths. Counts at each rank sum to that rank. No failure explanations constrain the order.

**Theorem.** There is a simultaneous realization if and only if the following test holds for each pair of ranks. For the later vector minus the earlier one, let the elapsed length be qw+r with 0≤r<w.

* Every entry must be at least q.
* At most w−r entries can equal q.

Thus even for arbitrarily many chains every impossible family has a certificate of at most two observed vectors, allowing endpoints as background. Any proposed new vector extends a feasible family precisely when it passes all its comparisons. The pair test involves counts alone. We do not require an oracle for two-observation scheduling.

[Pinwheel scheduling](https://doi.org/10.1007/BF01187034) uses recurring deadlines. This result treats finite words with equal window lengths and arbitrary exact intermediate cumulative observations. F282's two-chain result allows a richer background of negative explanations. Its threshold proof is unnecessary here. No claim of absolute novelty.

## Necessity

Take q disjoint full windows from the start of the interval. Each meets every chain. Each chain contributing exactly q is absent from the remaining r positions. That tail lies inside some full window because N≥w. At most w−r chains can be absent from the tail.

## Constructive sufficiency

Maintain the pair test while inserting the next unobserved rank t+1 after an observed t. For an interval at t call the indices with difference exactly q its deficient set D and call r its residue. All intervals below have one end at t.

For a past interval of length qw+r, extending it one step reduces the allowed size of D by one. If it was tight, meaning |D|=w−r, choose the next action in D. Otherwise any choice works. This includes r=w−1 when the lower bound rises. For a future interval the length decreases by one. At positive residue forbid D, since decrementing any other coordinate can add at most one deficiency. At zero residue any choice works because the lower bound drops by one and at most one entry can attain the new bound.

Here is the key comparison on either side of t. Process intervals in increasing length. If the old residue is u and the new one v≥u, the new deficient set is a subset of the old. If v<u it adds at most u−v indices outside the old set. Indeed, subtract the shorter interval from the longer. Its lower bound is the difference of the quotients in the first case and one less in the second. In the second case each new deficiency outside the old set attains that reduced bound, whose multiplicity limit is u−v. In particular the two tight sets, when both are tight, must be nested by size. In the second case the size change saturates the bound on additions.

Suppose there is a tight past set. Take a smallest one A of size h, satisfying every past constraint if we choose inside it. Its residue is w−h. For a future set B of positive residue s, the pair test between the two outer endpoints gives

    |A ∩ B| ≤ max(0,h−s).

If s≥h, the combined interval carries into the next quotient, forbidding a common deficient entry. Otherwise a common entry is deficient for the combined interval. Consider future cuts chronologically. Only new record lows of positive residue can add to the forbidden union, by the comparison on one side. The first residue s<h forbids at most h−s entries of A. Each later record can add at most the drop since the last record. At least one member of A survives.

If there is no tight past set, consider the earliest future interval of positive residue s. If there is none any chain works. Subtract its quotient q from all its entries. If a residual entry is at least two, it can never be deficient later since residual entries can drop by at most one relative to this interval. Otherwise the residual is binary with sum q(w−m)+s≥s. At most m−s choices are initially forbidden. Again the sum of later record drops is at most s−1. This proves existence in all cases. Sol fill285 independently checked both cases and the exact multiples.

All old comparisons persist. The new unit interval itself passes. Induction fills the word, since each unit increment is nonnegative and sums to one. The comparisons of length w then imply every required window. Moreover every letter respecting the stated past and future restrictions is safe at the insertion step.

## Controls

Run python3.13 -B direct.py. Enumerate words and every subset of their interior cuts, grouping identical observations and accepting if some source word is legal. The enumeration covers nested nonnegative observations with positive chain totals up to relabeling. Nonnested observations fail the test immediately. At (N,m)=(7,2),(6,3),(5,4),(6,4) for every span from m to N, all 24792 panels agreed including 14278 feasible panels. Fill each accepted panel. During left-to-right filling, checking the most recent w completed ranks is enough, since a longer new interval decomposes into full verified windows and a shorter tail. Seed 285 supplied another 120 larger feasible panels through 17 chains, filled with both tie orders. 224576 units, inference unknown. Saved 9cdee035b79da5148d518f49e58f2ea5ace0d0838256ae2446be48767c36faf9, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. EVIDENCE.sha256 digest 28ca6d0e305607076c338f445bbebee30c87de4c84a1158f18a84c52ec15719d.

Next seek a scheduler nearly linear in input size and output length, without materializing all pairs.
