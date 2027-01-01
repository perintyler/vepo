# Exact two-wave capacity with erasures

Saved aee01e23cc4f4185048baba833464a390fd3922121ea673d6136a797e5257d81, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 9108f685bfa778d47baef7d72a5db2aec6568be050d1869aee6fec8276f9bd95.

Allow every conflict, and every safe input with at most d empty pairs. As in F566 detect a marked A at or above a marked B by singleton queries. With two batches and total n+c, the largest chain length is exactly

    N(c,d) = 3c + 2 sum_{j≥1} max(c−jD,0),     D=d+1.

For fixed d the leading term is c²/D. Once d≥c−1 this exactly recovers the arbitrary-state 3c law. For d=0 it recovers (c+1)^2−1 from F565. This interpolates between asymmetric [ordered search in rounds](https://arxiv.org/pdf/2012.00738) with mandatory verification and arbitrary safe inputs. No assertion of novelty over all search models.

## Grid upper bound

Let the first batch be A,B index sets. Each has cardinality ≤c by the extreme clean cuts. For every untouched index assign the cell

    (i,j) = (floor(number of earlier A purchases / D),
             floor(number of later B purchases / D)).

The first and last untouched indices of a cell enclose at most d purchases per sign since both counts stay in their respective bins. The window including both endpoints qualifies in F566. Hence this cell contains at most f(i+j)=max(c−D(i+j),0) untouched indices, charging its outside A prefix and B suffix. This works for double purchases too.

The distinct cells form a path with first coordinate increasing weakly and second decreasing weakly. Extend to a unit-step path from the vertical axis to the horizontal, inserting intermediate cells. This cannot decrease the sum of nonnegative bounds. Swapping a right step followed by a down step to down then right lowers the intermediate coordinate sum by two, so cannot decrease the bound. Following the axes therefore maximizes it. Sum along both axes counting the origin once and add at most 2c touched indices. Sol independently obtained the same bound by greedy saturation windows, recorded in review.md.

## Construction

Write c first B purchases then c first A purchases. Insert a central gap of c untouched positions and gaps of size c−k on each side at distances k purchases outward from the center for positive multiples k of D below c. By the F566 endpoint rules any nonempty qualifying window starts outside B and ends outside A. It cannot reach two different gaps because there are D purchases of a sign between them. A window meeting the center stays there. On the left it starts in a gap and its B purchases inside plus after total k, leaving space c−k for the untouched span. Mirror on the right. An empty window charges at most c since only one sign can count there. This proves achievability. Shorten gaps to reach any n≥2c below capacity. For n≤2c split positions between a B prefix and A suffix of size at most c each, with no nonempty qualifying window.

## Checks

Python3.13.12 -B offline.py and edge.py. All first masks through five, and through six for d≤2. Saturating construction through c=12 and 0≤d≤c. At n=7,c=2 there are five first masks working with no erasures and none with d=1 or 2, after the extreme-cut filter. 1380546 inclusive units. Inference unknown. Next build a reader that certifies its negative decisions even if the density forecast fails.
