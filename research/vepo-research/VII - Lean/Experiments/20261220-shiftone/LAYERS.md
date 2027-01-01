# Reading the top clique coefficient

For the same binary menus as ONE.md, let the deficit be 2q. The theorem EndTrim.Layers.oneAnswer composes the one-query identity with a signed inclusion–exclusion calculation. It requires an explicit hypothesis on the sizes of intersections. It can be used to check a marker construction independently of the decoder.

## Inputs

* P is the middle site count minus q. D is the number of A markers in the middle. K is a replication count.
* Every selection includes endpoints 0,q. Choose n further positions from 1 through q−1. Thus the layer called n in Lean corresponds to k=n+2 in Round 16.
* An explanation at shift i has pad deficits 2i and 2q−2i. In particular all internal markers are long.
* For any j≤n+1 and any selection of j interior positions, require precisely 2^(P−(j+2)D+Ke) distinct words admitting all its explanations, including the endpoints. Here e is a supplied score between 0 and h(j)=(j+2)(j+1)/2. This is Model. No condition is imposed on larger selections.
* Budget includes the phase guards in TRIMS.md, q≥2, P≥(n+3)D, D≥K max(h(n)+1,n+3), K≥(n+1)digits(q)+2 and g+Kh(n)≥(n+3)D+digits(2q)+2. For positive numbers digits is the binary length.

## Direct decoder

1. Recover the exact mixed trim result U using ONE.md. The desired answer m counts selections with e=h(n).
2. Set W=2^(P−(n+2)D+Kh(n)). Multiply U by (−1)^n. Add W/2 for even n or W/4 for odd n.
3. Divide by W using floor division, then reduce modulo 2^K.

All layers below n are multiples of W·2^K. Complete selections contribute W each. Current incomplete selections add between 0 and W/4. Signed truncation subtracts between 0 and W/4 by Bonferroni. The phase correction has magnitude at most W/4, subtracting for even n and adding for odd n. The prescribed bias therefore puts the combined residual in [0,W). The target count is strictly below the modulus. This extraction needs no reconstruction of the other coefficients.

For an error known only to lie in an integer interval [lo,hi], robustLaw proves that some decoder works uniformly exactly when hi−lo<W, for modulus at least two. Adding −lo suffices. At width W the two allowed answers 0 and 1 can already give the same measurement. Particular word instances may permit tighter bounds.

## Explicit parameters and limits

For t≥n+4 and 1≤L≤4t³ take K=16t², D=16t⁴, g=64t⁵ and q=10L(g+1). explicitBudget proves all numerical conditions given the exact marker count and Guards. This simplifies parameter selection and makes very large instances. The controls test the arithmetic without allocating them.

direct still requires Model. For an actual reduction one must exhibit a polynomial-size middle, prove its guard conditions and intersection sizes, and identify its highest-score selections with graph cliques with the right multiplicity. The conditional theorem by itself does not count cliques on arbitrary input graphs.

    python3.13 -B research/lean/layer_controls.py

The final control constructs synthetic layers, including signed perturbations, and uses the executable decoder. It does not claim that these artificial inputs are actual menu counts.
