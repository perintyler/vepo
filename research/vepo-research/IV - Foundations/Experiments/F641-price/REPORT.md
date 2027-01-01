# A closed comparison law from local tree prices

Saved 2af64d6196312a3829ef1438d011618b5407687ef91fbfa43714d4664bd70cb7, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 125c1435636e004861b063a34015c5702676c3efd5ce531d06437864ecc33f8b.

Take fixed positive incident error allowance D, threshold k=2D+1 and at most r changes per binary label, 1≤r<k. As the ordered history length tends to infinity, the minimum fixed comparisons per snapshot tend to

    α = (k+1−1/B)/2,
    B = 1 + k + ... + k^s                 for r=2s+1,
    B = 1 + k + ... + k^(s−1) + k^s/(k+1) for r=2s.

By F638–640 it suffices to optimize the finite directed-message law. Compare [Moore bounds via branching neighborhoods](https://web.math.princeton.edu/~nalon/PDFS/ahl1.pdf). Here distance separates low-degree roots and the objective is average cost with a small-set boundary guarantee. Arbitrarily high degree vertices must also be priced. Sol independently derived a neighborhood-counting proof.

## A dual certificate

For message i>s put w_i=0. Start w_s=1 if odd and 1/(k+1) if even. Recurse w_i=1+k w_(i+1) down to w_0=B. Consider a vertex of degree k+j, incoming values x and outgoing y paired by port as in F640. We claim

    (1−j)B + sum_ports (w_x−w_y) ≤ 1.

When j=0 all outputs are 1 and every input is ≥r by the vertex test, of weight zero. Hence equality. For j=1 the smallest two inputs must sum to at least r. In the odd case at most one has positive weight. In the even case two or more such inputs must all equal s, contributing at most (k+1)w_s=1. With a single positive input i the other k outputs have weight w_(i+1), leaving at most 1.

For j≥3 the total incoming weight is at most (k+j)w_1 ≤ (j−1)k w_1. For j=2 and r≤3 use (k+2)w_1≤B+1 since w_1≤1. For j=2 and r≥4 at most two inputs are 1. Otherwise one plus the three smallest is at most 4, violating the vertex test. Thus incoming weight is at most 2w_1+k w_2=3w_1−1≤B+1. Outputs can only lower these last bounds. Summing cancels all port prices by balance. This forces average j at least 1−1/B as required. At r=3 a k+2 vertex can tie, explaining the unbalanced example in F639.

## Sharpness

Use k+1 copies of rooted trees with exactly k children per internal node. For odd r≥3 use depth s and link corresponding leaves across copies into cliques. For even r use depth s−1 and attach k new vertices per leaf position, each joined to all k+1 leaves at that position. Each root has degree k and every other vertex degree k+1. The number of vertices per root equals B. For r=1 simply use a k-regular graph.

Take a finite cover of girth greater than r by F640. The tree parts lift to disjoint trees. Distinct roots remain at distance at least r, since a path must travel down and up through the tree layers and traverse at least one extra edge for odd r, two for even r. A forbidden induced set of size at most r would be a forest. No component can be a singleton. Both leaves of any longest path must be roots since every nonroot needs two internal neighbors. This violates the distance bound. Thus the local graph works, and F638 supplies ordered histories.

## Evidence and scope

Python3.13.12 -B -P offline.py. Exact integer price checks over odd k=3,5,7,9, all 1≤r<k, and 0≤j≤4. Inputs above s may be grouped at r+1 since their price and the prices of any output using them are zero, and rounding upward only relaxes the vertex test. Counts of the sharp constructions agreed with every fraction. 438830 inclusive units. Inference unknown. The closed form does not extend unchanged when exterior witnesses are possible, as F639 shows. Next determine whether requiring an insider witness causes a cost gap at every threshold or only exceptional ones.
