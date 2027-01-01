# Minimizing mixed groups can force more binary verification

Saved 4213655a78c704761a3a3e515ec03479850664165a062eb55b36bf2ae8b0e48d, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 2541025ab14876e3f274956521b6841a0f71caf42cecee0d0470582529826e41. F476 setting. As n grows let i/n→a, (N−j)/n→c, ℓ=1−a−c>0, 0<a<c. Write M for total mixed occurrences and B for total conditional worst-case reads after counts with a fixed disjoint XOR menu and two batches. Any layouts with asymptotically minimal M obey

    M/n² → 2+2aℓ    implies    liminf B/n² ≥ 10/3 + ℓ/3 + 4aℓ.

The second bound is attainable on the aligned sequence below. The original near-first placement attains 10/3+4cℓ. Thus when 0<c−a<1/12 a leading-order mixed optimum cannot be a leading-order binary optimum. Even optimizing the pair menu cannot repair it. The argument relies on a fixed bounded-incidence interface, unlike arbitrary linear second queries in F463.

## Geometry forced by the mixed optimum

The F476 lower bound is a sum of nonnegative per-group slacks. Each of the two groups holding a repeated file must cost V+o(n²). Each ordinary partner has distance to H at most that cost. The normalized piecewise concave distance of F476 has a unique minimum at the later position since V<U and the empty-set cost is strictly larger. By continuity and compactness both partners in each group are within o(n) positions of j.

Temporarily treat each repeated file as appearing only at j. The effective site multiplicities are three everywhere except one site at i and two at j. Among ordinary groups not holding these files, those not on consecutive positions have total shortest covering arc length o(n). Indeed on an arc of d≥3, d≤2N/3, excess over 2N−3 is at least (d−2)(N−d−1), by the gap product bound. Their combined excess is o(n²). The two repeated-file groups add only o(n) effective arc length. Discard cuts meeting any exceptional arc or a bounded neighborhood of it or the endpoints i,j and the time origin. This discards o(n) cuts.

## A local obstruction along the displaced interval

At a remaining cut just after event t let x_t count ordinary triples starting at t. Then x_t+x_(t−1)+x_(t−2)=3. The number h of ordinary crossing groups is x_t+x_(t−1), and the left-site count modulo three is x_t+2x_(t−1). Groups wholly on one side contribute zero residue. Across the interval from i to j the residue is nonzero, elsewhere zero. On each clean stretch the x values repeat with period three. Nonzero residue forces a permutation of 0,1,2. Thus h cycles through 1,2,3. Zero residue gives either 2,2,2 or a permutation of 0,3,3. Sol current477 independently gave the residue argument. Losing incomplete periods on o(n) stretches costs o(n) cuts.

Now take two clean cuts separated by more than three positions. Their ordinary mixed groups are disjoint. A fixed XOR joining a member of the first set to one in the second can matter for only O(1) such cut pairs, since each ordinary group spans two cuts. All such interactions therefore affect only O(n) windows. The repeated-file groups have at most six external neighbors, whose ordinary cut ranges can be discarded too. Known constant groups reduce any remaining external XORs to direct questions.

On the remaining windows the two boundary sets and the repeated-file set must pay separate worst cases by independence. Each boundary with h=0,1,2,3 costs respectively at least 0,2,4,5 by F463. Thus the nonzero-residue stretch pays 11/3 per cut on average, while the others pay at least 10/3. Each cut participates in N−1 pairs. The two repeated groups are mixed precisely for windows including i but excluding j, up to the discarded cuts. This adds four reads on V+o(n²) windows. Ignoring all discarded windows loses only o(n²) from these bounded lower-bound terms. This proves the inequality.

## Construction and check

For n a multiple of 54, take i=n/6+1 and k=7n/9+1 with j=k+1. F476's shifted triple starts give one row on (s,s+1,s+2) and two on (s+1,s+2,s+3) per intervening three-event block starting at s. Couple these three rows in a triangle with the slot order in offline.py. Every clean cut with h=3 in this stretch gets a full triangle. Every other boundary needs only direct reads or a triangle of the aligned blocks. Outside the exceptional endpoints there is no extra cost. The discarded windows in this construction number O(n) and each costs O(1). This gives the claimed equality.

At n=432 measured M fell from 425274 to 412800 while B rose from 725654 to 738896. Asymptotic binary coefficients are 314/81 at the original placement and 71/18 at any best realization of the shifted optimum, a gap of 11/162. No claim that either is globally binary optimal. Python3.13.12 -B offline.py reproduces first.txt using one bit per window and exact per-triangle costs. 532996 units with replay. Inference unknown. Next isolate the full tradeoff via a weighted objective.
