# Geometry of labeled interaction measurements

Saved a5b72af9cf9de0262daf3da8d8404d04566e2ddc07d6da04543efe14a954b9e6, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 52037e90cedf5f606a39a93857f55f5744307f13f6e4837c8758df66506da22d.

Consider F587's known allowed discovery sets C with the empty set and all singletons. A t-site view comprises all labeled joint marginal laws on ≤t sites. Its linear span is exactly the multilinear polynomials of degree at most t on C by inclusion-exclusion. Thus the order necessary and sufficient for uniformly optimal named choices is the real interpolation degree of C. [Moran and Rashtchian](https://arxiv.org/pdf/1511.08245) develop the interpolation-degree and VC bounds. The additional step here is the decision necessity from F587.

## Ordered releases

If each row in one common order has at most r≥1 runs of ones, the family of all such rows has interaction order min(m,2r). On any 2r+1 positions the alternating trace starting and ending in one is impossible. A missing trace gives a vanishing indicator polynomial whose leading monomial is the product of the corresponding coordinates, so that product reduces to lower degree. Iterating gives the VC upper bound in general. Conversely every pattern on the first min(m,2r) positions, extended by zeros, occurs. A full cube requires its full degree by the Boolean inclusion basis. There are sum_{j≤2r} binom(m,j) rows by counting paired interval endpoints among m+1 boundaries and using Pascal's identity.

For an explicit reconstruction take any named selection, write its flags in order y_1..y_l, with y_0=0. Its number of new runs is K=sum y_i(1−y_{i−1})≤r since taking a subsequence cannot increase the run count. The miss indicator equals sum_{j=0}^r (−1)^j binom(K,j), of degree at most 2r. Equivalently expand the binomials over j distinct starts. Under bounded absolute error η on every required raw moment, the error in miss probability is at most η sum_{j≤r} 2^j binom(l,j). This is a sufficient stability estimate, not an optimal one. At r=1, expected hit is the sum of individual probabilities less the sum of joint hit probabilities for successive selected sites. The F586 path recurrence can therefore use labeled pairs directly.

## A representation that breaks equality with VC

Use k≥2 original coordinates and one tag per nonempty subset A of those coordinates. Include zero, every unit and each original pattern A alongside exactly its own tag. The original positions are shattered and no trace of size three containing a tag is shattered since a tag occurs on only two rows. VC dimension k. Fit arbitrary values on zero and units by an affine polynomial. For each remaining row the product of its tag and any one of its marked original bits isolates it. Interpolation and exact decision order are two. This separation uses exponentially many tag sites, whose representation cost should be counted. Sol independently obtained the same construction.

Python3.13.12 -B offline.py checks the finite identities, rank certificates and run polynomials through length eight and r=3 plus selected tagged examples. 1044256 inclusive units. Inference unknown. Next determine the order for connected discovery sets in a branching dependency graph.
