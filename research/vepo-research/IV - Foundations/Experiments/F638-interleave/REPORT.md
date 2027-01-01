# Local constraints determine asymptotic comparison cost

Saved 2af64d6196312a3829ef1438d011618b5407687ef91fbfa43714d4664bd70cb7, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 4dd48a2a5b1892319b99b67728c2aea88a29e5be47fe93521c26f5d473e367ed.

Fix change limit r≥1 and threshold k=2D+1≥3. A local graph H has b>r vertices and for every nonempty subset of size at most r, some vertex on either side has at least k crossing edges. This uses the [external neighbor](https://engineering.purdue.edu/~sundara2/papers/journals/tcns_robust.pdf) criterion on small sets alone. Let e(n) be the fewest edges in a fixed graph ordered to distinguish every permitted history. Then

    lim e(n)/n = inf_H |E(H)|/b.

F637 proves necessity because any r vertices can be r separate runs. Sol notes that the strict b>r requirement matters when joining copies. An entire component on at most r vertices would itself violate the criterion.

## A deterministic lifting argument

Use H as a column graph if b≥2k−1, otherwise two disjoint copies as a column graph. Write p for the column size. Every nonempty subset of at most r column vertices still has a witness. The minimum degree is at least k, so for each nonconstant binary pattern on p rows there is a permutation of a column that witnesses it. Assign one vertex to the less numerous color and k neighbors to the other color, which has enough places.

Take a finite list of permutations covering all nonconstant patterns, of length P. Cycle through this list for any number of columns at least (2r+1)P. Order the disjoint columns row by row. Suppose a nonconstant cyclic word with at most 2r transitions has no witness. A nonconstant column needs at least r+1 of each color. Across consecutive columns the sum of Hamming distances is at most 2r, counting within-row transitions. On closing the column cycle the last column is compared to a rotation of the first. Thus the cyclic total variation of column weights is at most 2r. Their range is at most r. Constant and nonconstant columns cannot coexist, and constant columns cannot have both colors since p>r. All columns must be nonconstant. There are at most 2r changes in the column pattern along the linear list, so some consecutive P columns have identical nonconstant pattern, contradicting coverage. Sol gave a different construction via separated points on a circle.

For every sufficiently large n take enough columns and insert the remaining fewer than p vertices in distinct gaps, each attached to k old vertices. On restriction to the old positions transitions cannot increase. A nonconstant restriction already has a witness, and otherwise any differing new vertex has k crossing neighbors. Added cost O(kp) suffices for the limit.

## Exact eventual cost for r=2

Use H=K_(k,k+1). Singletons work. For a pair either its two vertices have no connecting edge or its higher-degree endpoint still has k crossing edges. Take P=C(2k+1,k) permutations, placing the smaller color within one side. Any five full lists suffice. Each column has density α=k(k+1)/(2k+1). The lower bound from F637 is ceil(αn).

To attain rounding exactly for all sufficiently large n, reserve t positions with 6k≤t≤8k in the required residue class modulo 2k+1. Use the above columns on the other positions. Insert the t new vertices one per distinct gap. Give these new vertices their own local graph with M=ceil(αt) edges. When the old positions are constant, at most two new positions can differ, so that graph suffices.

Write M=ka+q with 0≤q<k and h=t−a. Use a low vertices and h high vertices. For j=0,...,ka−1 join low floor(j/k) to high j mod h. The graph is simple as h≥2k, and high degrees are balanced with minimum at least k since a≥h. These size inequalities follow from kt/(2k+1)−1/k≤h≤kt/(2k+1)+1. Add a matching on the last 2q high vertices. This covers every high vertex of degree k, since total deficit below k+1 is at most 2q. Indeed 2M≥kt+h follows by rounding t(k+1)≤2M+M/k down on the right. Thus minimum-degree vertices are independent, exactly enough for local recovery on subsets of size ≤2. Total price is ceil(αn).

## Evidence

Python3.13.12 -B -P offline.py. Checked coverage of all nonconstant seven-bit patterns by 35 bipartitions at k=3. None of 36 sampled schedules on two to four columns worked, seed 638. No claim about minimal seed size. Balanced extensions attained the desired counts and degree conditions throughout t=6k..8k for k=3,5,7,9. 1244082 inclusive units. Inference unknown. Next derive a smaller seed and examine the next change threshold.
