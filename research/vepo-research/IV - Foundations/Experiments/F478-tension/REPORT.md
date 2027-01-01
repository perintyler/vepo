# Cut imbalance carries a sharp local price

Saved 4213655a78c704761a3a3e515ec03479850664165a062eb55b36bf2ae8b0e48d, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 20fc1eefc8bc8fcc7b2944cd966c057c33abcd7c3b2fc9dcc908a1cffdd3b62e. On an ordered line take events with at most three sites each, b events having fewer. Partition into G groups of three distinct event positions per group. At cut t just after an event let h_t be the number of groups crossing the cut and r_t the cumulative site count modulo three. Write I for the number of cuts with nonzero r and E for the sum of the group spans minus 2G. Then

    Σ (h_t mod 3) ≥ I − E − b,
    3 Σ ceil(5 h_t/3) ≥ 10G + 4E + I − b.

The second follows since Σ h_t = 2G+E. The coefficient one on E in the first is best possible up to O(b+1). This measures the information needed to decide a cut with F463. For an interval cost from its two cuts one must additionally control overlaps and shared queries.

## Proof by the signed cut update

At a cut write a,d for the numbers of crossing groups with one and two sites to its left. An event with q≤3 sites starts w groups, advances u from one to two, and finishes v. The new state is (a−u+w,d−v+u). Skipped interior incidences g=a+d−u−v sum to E. Define P to be −1 at (2,1),(1,2),(0,1) and zero elsewhere. Sol tension478 found this potential and the sharp example. Let F be h mod 3 minus the indicator of nonzero r, evaluated at the new state, where h=a+d and r=(a+2d) mod 3 at either state.

Claim F+g+1[q<3]≥P(new)−P(old). If new h≥4, then h=g+q−v≤g+3 gives g≥1. If F is negative here, h≥6 and g≥3. Otherwise F≥0 suffices. If new h≤3 then F≥P(new) by listing the states. Only a full event without skips starting at P=−1 needs checking. Its new state is (3−a−d,a). The three transitions from the exceptional states above end respectively at (0,2),(0,1),(2,0). Substitution proves the claim. Telescoping gives the first bound since endpoints are empty.

At triples (i,i+2,i+3) for consecutive starts, E is one per group with bounded b and almost all cuts have state (2,1), yielding nonzero residue but h divisible by three. The coefficient is sharp. The ordinary aligned and shifted constructions of F477 attain the leading prices 10/3 and 11/3 on long stretches.

Python3.13.12 -B corrected.py reproduces second.txt. The first attempt stopped on a sign error in an auxiliary modular check. See AMEND.md. Three thousand seeded random partitions and periodic controls through length 3000. Reserve 494910 units including failed attempt and replay. Inference unknown. Next separate short and long spans to obtain a global two-batch bound with paired records.
