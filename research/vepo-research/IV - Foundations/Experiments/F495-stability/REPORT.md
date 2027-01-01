# How many labels unlock the combined gain?

Saved e314685c2c9f8593a6ed93350efe778a7121421b828cdf80458c1f3bf072b640, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 2dd1849517e0517f9d95d8955e0505421ef6faddf979c5eb5afd677079329caa. Use F494 with the law of m unverified votes known or estimated from N independent panels with ln N≥C m for sufficiently large absolute C. Also obtain L≥1 independent tasks with ℓ labeled votes each, 1≤ℓ≤m, selected independently of their results. Set φ_m(j)=j ln(e m/j) and

    d=max({0} ∪ {j∈[1,ℓ] integer with φ_m(j)≤ln L}).

The uniform .03 expected absolute error horizon for majority pricing is of order m²(1+d)² as m grows. AMEND.md extends the initial ℓ≤√m regime to all ℓ≤m. In that initial regime 1+d is comparable to 1+min(ℓ,ln L/ln m). In particular the population horizon with ℓ about √m requires ln L of order at least √m ln m, and a sufficiently large such multiple suffices.

This is a stability refinement of F494. Related statistical coefficient bounds appear in [Vinayak et al.](https://proceedings.mlr.press/v97/vinayak19a/vinayak19a.pdf). Sol stability495 independently excludes any fixed polynomial label budget at H≥m^(2+ε) for ℓ≤√m.

## Upper

Use F494 to approximate f_H within .01 by a polynomial P using all even powers through m and odd powers through b=floor(d/C₀), with C₀ a sufficiently large constant. This is possible at a small enough constant times the claimed horizon. Its norm on [0,1] is ≤1. The full monomial coefficient norm is exp(O(m)) by the Chebyshev expansion. For 1≤b≤m the sum through degree b is at most exp(C₁φ_m(b)). Indeed on a complex circle about zero of radius (b/m)² each shifted Chebyshev polynomial T_i(2z−1), i≤m, has magnitude at most exp(C₂ b). To see this, both roots of w+w^(−1)=2(2z−1) have modulus at most 1+C₃ b/m by the quadratic formula. Use T_i=(w^i+w^(−i))/2, sum the bounded Chebyshev coefficients, then apply Cauchy's formula for each coefficient. The extra polynomial factors in m are absorbed by φ_m(b)≥ln(e m).

Estimate each even moment by products of raw signs on unverified tasks. For each odd moment use products of correctness signs on verified tasks. Expected absolute error from sampling is bounded by the corresponding coefficient sums divided by √N and √L. For b=0 the latter error vanishes. Otherwise φ_m(b)≤(1+ln C₀)φ_m(d)/C₀, so the errors vanish with large enough constants.

## Lower

Put r=min(ℓ,64(d+1)). Take F494's signed contrast for even degrees through m and all positive degrees through r. Split into two probability laws and scale X down by a fixed small factor a. They agree on every unverified panel law. Their target gap is >.12 for sufficiently large H of the claimed order, since r+1≤65(d+1) and a is a fixed constant. In applying the concentration proof from F494 replace H by Ha² in its tail inequality.

For j≥1 their moment difference is a^j B(j)/(1+j)^3 divided by the positive mass of the signed contrast. This divisor is at least one because the atom at zero has mass −1. For 1≤j≤m all even factors with i>j have log modulus at most −2j/i. Summing gives

    |B(j)| ≤ (C₄ j/m)^j.

If r=ℓ the labeled observations also agree exactly. Otherwise Walsh orthogonality on fair signs as in F489 bounds squared single-panel TV by

    Σ_{j>r} binom(ℓ,j) (C₄ a j/m)^(2j)
    ≤ Σ_{r<j≤ℓ} (C₅ a² j/m)^j
    ≤ C₆ exp(−φ_m(r)).

The final bound follows by taking C₅a²≤1/(2e), retaining a geometric factor, and monotonicity. When r<ℓ we have ln L<φ_m(d+1) and φ_m(r)≥64 φ_m(d+1)/(1+ln 64). Thus L times the single-panel TV tends to zero. Common data mass proves the required lower bound.

## Diagnostics

Python3.13.12 -B offline.py reproduces first.txt. Exact rational products, attenuation, fair-basis energies compared with enumeration of count probabilities and unverified cancellation. Values printed are half the absolute mass of the signed panel contrast before normalizing the two signs. At m=64, ℓ=8, r=4 the value is about 2.21e−15 and it vanishes at r=8. Scale 1/8 is a diagnostic choice. The proof allows smaller fixed scales. Charged 470672 terms including replay. Inference unknown. Next analyze finite N without the high-precision agreement assumption.
