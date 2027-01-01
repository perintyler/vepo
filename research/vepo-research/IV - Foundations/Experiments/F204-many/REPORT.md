# Parallel search from opposite margins

In F203's model recover an unknown permutation by cell queries. Within each of R batches all questions precede any answers. For R≥3 there is a deterministic strategy using at most

    n²/2 + n²/(4(R−1)) + O_R(1)

queries. Equal row groups use n²/2 + n²/(2R) + O_R(1) when querying all cells in each remaining rectangular group. Skipping the final position per row saves at most n for that method. Thus equal rows lose even in the leading coefficient. Three batches cost at most 5n²/8+O(1), refuting my initial guess of two thirds. Sol three_waves supplied the three-batch construction. The following extension needs an argument when the initial rectangle gets more hits than the worst-case minimum.

## Schedule and proof

Partition n as a+N with a=floor(n/2). Set d=a−floor(a/(R−1)). Partition d as evenly as possible into R−2 sizes x_i, and N as evenly as possible into R−1 sizes y_i. Query a rows against n−d columns. Mark every hit and retire both endpoints. The p≤d unresolved rows among the a, called X, must go to the d untouched columns V. The N−d+p unresolved columns among the n−d, called U, must go to the N untouched rows Y.

In the next R−2 batches, simultaneously query the next x_i rows of X against all remaining V and the next y_i columns of U against all remaining Y. Always clip to the available count. Retire the hits. Every selected endpoint produces a hit and these two tasks never collide. In the last batch query the residual square. At this point X has run out. The remaining columns from V and U together have exactly as many positions as Y.

Put C(z)=((sum z)^2+sum z_i²)/2. Processing groups of sizes z on a full common side of size sum z costs C(z), by summing group size times remaining size. At p=d the total cost is

    a(n−d)+C(x)+C(y) = (n²+(a−d)²+sum x_i²+sum y_i²)/2.

The 2(R−1) sizes on the right sum to n and all are within O(1) of their common mean for fixed R, proving the displayed bound.

For smaller p, write h=d−p. Truncating the X sequence saves at least h²/2. Indeed the actual side sequence has the h unscheduled positions left at the end, so its cost equals (d²−h²+sum actual_x_i²)/2. On the U side, if h≤y_last no early group clips and its cost including the residual is unchanged. Otherwise the last square has side h, increasing the sum-of-squares contribution by at most h²/2 while all preceding sizes only decrease. The two effects cancel in the required direction. The case p=d is feasible by matching d distinct X into V and completing, so the cost formula describes an actual worst branch of this algorithm.

## Tests and scope

Run python3.13 -B check.py then python3.13 -B many.py. The former explicitly recovers every permutation through n=9 using the reviewer's three-wave rounding (d=floor(n/4)), checks overhead at most one and searches all indicated rectangular parameters through n=120. That rounding also achieves the same leading coefficient by the sum-of-squares identity. The latter checks the clipped schedules on every permutation through n=8 for R=3 through 8. Total 514893+277398 guarded permutation or parameter cases. Inference unknown.

Nearest comparison is [hidden matching by edge queries](https://arxiv.org/abs/2507.03151) for unrestricted feedback. [Queries on sets](https://sites.bu.edu/phenogeno/files/2014/06/learning-hidden-matching.pdf) change the oracle. Our contribution here is a bounded-batch construction. No general optimality or novelty claim. The strict gap above one half remains open here for fixed R≥3. A promising rival is to pipeline more than two groups in a single batch by leaving a staircase of previously excluded cells.

Saved cb61e31bf58ac923ecbf8be97b45591ed51e2eb908acffc2302b893be6f88012, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 2c1624bfc4a2c10726b9c2d76f38c874a979ec88289815147d6fcc61fd84db27.
