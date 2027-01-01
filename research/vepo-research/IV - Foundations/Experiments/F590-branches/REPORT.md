# Branching sets the exact information order to within one

Saved a5b72af9cf9de0262daf3da8d8404d04566e2ddc07d6da04543efe14a954b9e6, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 74e2dfaaf8f2ba572c0ce8119d55d6aa946123fdfa52fadaecc9d0ad0910e228.

Let G be a connected undirected graph on m≥3 sites. Allow the empty and all connected induced discovery sets. Let L be the maximum leaves of a spanning tree and d the interaction order of F589. Then

    L ≤ d ≤ VC ≤ L+1.

Both degree values occur, and equality of d with VC can fail. The maximum-leaf VC bounds are established graph theory, see [Munaro](https://pureadmin.qub.ac.uk/ws/portalfiles/portal/186487218/paper.pdf). Our application is the order of information needed for optimal named decisions and the separating example.

Fix the internal vertices of a maximum-leaf spanning tree to one. Every choice of leaves remains connected, giving a full cube of dimension L. Shattering X requires paths between any two members whose interiors avoid X. This also suffices by unions from a selected root. The union of such paths from one root to all other members has all those others pendant. Take a spanning tree and extend it one vertex at a time without decreasing leaf count. This proves the upper together with F589. Paths and stars both have treewidth one, but respective degrees 2 and m−1 for m≥3 (the star is missing at least one subset). For a complete graph d=m. For a cycle d=3 since the m(m−1)+2 rows exceed the degree-two dimension for m≥3. This refutes the initial L equality. On a disconnected graph with at most one connected discovery set per outcome, use the maximum of the component orders by fitting the empty value once and summing local corrections vanishing at empty.

## Dual criterion and a six-site separator

Sol supplied a useful criterion. Degree exceeds L exactly when some nonzero multilinear polynomial of degree ≤m−L−1 vanishes on every disconnected nonempty subset. Extend a vector orthogonal to low-degree evaluations by zero off the allowed family. Its expansion in products of sign coordinates uses only degrees above L. Multiply by the full parity character to complement those degrees, preserving support. Reverse the construction for sufficiency.

Take the complement of a disjoint three-vertex path and triangle. L=4 by maximum degree four and absence of a universal vertex. The five vertices except the path center are shattered since that center connects every pair in the triangle part. For an affine polynomial zero on disconnected sets, the triangle part's three pairs and triple force the intercept and their three coefficients zero. The missing path edges and the disconnected path triple force the other three zero. Hence d=4 while VC=5.

## Replay

Python3.13.12 -B offline.py and six.py. Every connected graph on three through five labeled vertices covered up to isomorphism, then the six-site challenge directly. Compute L by maximizing the complement size of a connected dominating set, equivalent by making outside sites leaves and conversely taking the internal vertices. For degree rank use avoidance monomials indexed by deleted sites B. In the basis of the empty indicator and indicators of nonempty connected subsets contained in each connected region, avoidance is empty plus one entry per component after deletion. The basis is triangular. Exact elimination matches VC through five, failing on the six-site challenge. 1307968 inclusive units. Inference unknown. Next ask whether cheap separators allow near-optimal decisions even at high exact order.
