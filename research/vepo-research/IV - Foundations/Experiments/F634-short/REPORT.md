# An unavoidable extra comparison

Saved 73985ad44d7e951bf312e98fe50c780941b081c72436d43e572b4396f12c8edc, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 5fefbdee544a422674d2cf2dd1b3d284fc4512b7f3067fc09c2450f20cb4a3a1.

Close F633. At n=4D+2, D≥1, put L=2D, k=L+1, N=2L+1 and B=ceil(Nk/2). The optimum is B+1. The proof uses symmetry of a matrix with prescribed [circular intervals](https://epubs.siam.org/doi/10.1137/0209001) to rule out equality with a degree sum.

## Construction

Use active vertices 0 through N−1 with the remaining extreme e=N. Include cyclic distances D+1 through 2D, degree 2D. In cyclic step-D order v_j=jD mod N add edges v_j to v_(j+1) for j=0,2,...,4D. This cycle visits every vertex. Only vertex zero has two new edges. The cost so far is B.

For each required cut use its shorter active arc. A length below 2D has a center with all k or more neighbors outside by minimum edge distance D. At length 2D the two centers c,c+1 have all initial edges outside. The left center fails only if it has its sole added edge to the right and the right center fails only if its sole added edge points left. If c=v_j this requires nonzero even j and odd (j−4 mod N) since D inverse is −4. Thus j=2. The only failure is the active arc D+1 through 3D. Add (2D,e) to supply the missing crossing. This proves the upper bound.

## Lower bound

Suppose B edges suffice. As in F633 choose an active extreme of interior degree at least k and let e be the other extreme. The N active vertices need degree at least k and there is only one further unit of degree. On the active cycle form the symmetric matrix of nonedges including the diagonal. Every ordinary row has size L. One exceptional row X indexed by x has size L−1 if e is isolated, L+1 if e has degree one. Indeed in the latter case x is its neighbor, necessarily interior.

Every length L cyclic arc A defines a required cut. If the active extreme lies in A then the actual interior interval is the complement of A in the active cycle. Otherwise the interval is A itself. An ordinary vertex can witness this cut only inside A because outside it has at most L available neighbors across, excluding e. Inside it must meet every active vertex outside A. Hence its row is exactly A.

Call an arc omitted if it has no ordinary row. Only x can witness omissions. If e is isolated we need X contained in A. If e has degree one there are two possibilities. A witness x inside A needs A contained in X and x in A. A witness x outside A must use e and every vertex of A, hence A is the complement of X. These necessary conditions suffice for the lower bound argument.

Select one ordinary row per nonomitted arc. With h omissions there remain h−1 unselected ordinary rows, so h≥1. Every column of the complete arc list sums to L. By symmetry, the sum of the remaining ordinary row indicators equals

    sum of omitted arc indicators ± singleton(x) − indicator(X),

where the sign matches |X|−L. This conservation argument is due to Sol for the degree-one case.

**Isolated e.** At x the sum is h−2, so h≥2. Since L≥2 and N=2L+1, two length L arcs containing the same L−1 points must be consecutive shifts and there are at most two. Their intersection is X, their union is an arc of length L+1. The remaining row is this union minus x. Its index lies outside X by symmetry with row x but in the union by its diagonal, hence at an endpoint. The other endpoint has a selected row containing both endpoints by symmetry. No length L arc can contain two points at cyclic distance L.

**Degree-one e.** There are at most two distinct length L subarcs of X. If two occur their union equals X, a length L+1 arc. One omission alone is impossible by the column identity, with a negative entry on X outside the omission and distinct from x. For two omissions, a subarc and complement still give a negative entry at the discarded point. Two subarcs give value two at x for one remaining row. Thus all three must occur.

Rotate X to [0,L]. The remaining two ordinary rows overlap exactly at x and are zero at both endpoints of X. Their indices a<b lie in its strict interior by symmetry and the diagonal. No selected row can contain both indices since then both remaining rows would contain that row's index. At most two arcs contain a and b, as the omitted complement contains neither. At least L−(b−a) contain both, forcing a=1 and b=L−1. The distinct indices a,b,x cannot fit if L=2. Otherwise the selected row at 0 contains x by symmetry with X, yet avoids a,b by symmetry with the remaining rows. No contiguous arc can reach x from 0 avoiding both. This excludes equality in every case.

Python3.13.12 -B -P offline.py. For D=1 through 13 the only deficient interval before repair and exact sufficiency after repair matched predictions. 1335392 units including replay. Inference unknown. Next construct an efficient decoder on edge-minimal panels.
