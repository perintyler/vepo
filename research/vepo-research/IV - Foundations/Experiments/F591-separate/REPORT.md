# Cheap separators turn full-order interactions into local choices

Saved a5b72af9cf9de0262daf3da8d8404d04566e2ddc07d6da04543efe14a954b9e6, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence b9116f105b119ba55e27e8d529dd43af80e1aea2b9affa3445676f35555e69e3.

For the F583 named cost assume each nonempty discovery set is connected in one known m-site tree. For every b≥1 there is a procedure using exact labeled marginal laws on groups of at most b+2 sites to return a selection within 2/(b+1) of optimum. The grouping only depends on the tree. Exact decisions may still require order m−1 by F590. The decomposition uses the two-boundary idea of [top trees](https://www.cs.uoi.gr/~loukas/courses/grad/Data_Structures_and_Algorithms/papers/p243-alstrup.pdf) to price an approximation in observation order.

## Construction

Root arbitrarily. Count remaining subtree sizes bottom up. If the current size exceeds b, force that vertex into the selection and pass zero to its parent. Each such vertex charges at least b+1 disjoint sites and leaves components of size ≤b. Close the forced set under pairwise least common ancestors. The added vertices have two descendant branches containing forced sites. In the compressed rooted tree connecting the original forced sites they are branching nodes, so fewer than the original number are added when nonempty. Equivalently take all unrooted branching junctions, as Sol suggested. Call the final set D. No residual component C can have three distinct neighbors in D, since the junction of their paths would belong to D and lie inside C.

Adding D to the optimum increases cost by at most |D|/m. A nonempty hit set R that avoids D lies entirely inside one component. Equivalently, R meets C and avoids its boundary iff R is nonempty and contained in C. Thus within each cell minimize local selection cost plus five times the probability of meeting C while avoiding both the local selection and its external boundary. These events are disjoint across cells. The empty outcome contributes a constant. This gives an exact solver after forcing, taking at most 2^b alternatives per cell. Marginal laws are an information model, not a finite-sample stability claim.

## Why exact fitting can remain hard

For any graph on m−1 leaves, use a star. Set δ=1/(4m²). Give each leaf singleton probability (1/m−δ)/5 and each triple of one edge and the center probability 2δ/5. Put the rest on empty. These are nonnegative probabilities. Up to constants the objective is δ per selected leaf, 1/m for selecting the center and 2δ per missed edge triple. All leaves cost less than the center. Any uncovered edge can be improved by adding one endpoint. The exact optima are precisely the minimum vertex covers. Sol supplied equivalent parameters. Computation and measurement differ even here. These restricted rows have size ≤3 and hence low interpolation degree, but exact optimization already encodes a general graph problem.

Python3.13.12 -B offline.py verifies cells and local events on all 24 increasing-parent encodings of five vertices, all connected rows and all cutoffs, plus all 64 four-leaf edge families. 440064 inclusive units. Inference unknown. Next determine the sharp order at vanishing regret using discrete approximation of absence.
