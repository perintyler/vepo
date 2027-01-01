# How many votes on one calibration task?

Saved 7763fed1199f06539d66a895203e33bb9911d9af8c773f414c90f1aace9f04f4, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence b84586a52214023be42a734d264a7f2df6bdcdb422e338d510b5e453fa643fbe. Equal binary truth prior, independent latent x∈[0,1] with arbitrary distribution. Votes conditional on truth and x are independently correct with probability (1+x)/2. Suppose one knows the exact law of panels of m votes on fresh tasks. For odd H let f_H(x) be the conditional probability that H votes elect the wrong outcome. To estimate E f_H to uniform additive accuracy 0.03 requires and suffices, up to constants,

    m of order H^(1/4) with truth labels
    m of order H^(1/2) with votes alone.

This is a population-law statement. [Tian, Kong and Valiant](https://arxiv.org/abs/1709.02707) and [Vinayak et al.](https://proceedings.mlr.press/v97/vinayak19a/vinayak19a.pdf) study recovery of binomial mixing laws with limited observations. Here we target a single voting functional and quantify the change in extrapolation caused by labeling.

## Why the exponents differ

Products of j correctness signs have mean E x^j. Products of j raw votes yield that value for even j and zero otherwise. Conversely these moments determine the panel laws by expanding each ordered path likelihood. Thus the identifiable subspace S is polynomials through degree m, restricted to even powers without labels.

Sol calibration488's exact minimax formula is the uniform distance from f_H to S on [0,1]. Integrate any approximant for the upper bound. For a positive distance the dual norm gives a unit signed measure annihilating S with integral equal to the distance by Hahn–Banach and representation of continuous functionals. Since constants belong to S its positive and negative parts both have mass 1/2. Doubling them yields two indistinguishable laws separated by twice that distance.

For H=2h+1 the derivative has magnitude H binom(2h,h) (1−x²)^h /(2·4^h) by differentiation. In the labeled case x=(1−cos t)/2 gives a periodic even function with Lipschitz constant O(H^(1/4)) since |dx/dt|≤√x. Without labels use x=|cos t| to get Lipschitz constant O(√H) and period π. A trigonometric polynomial of degree m achieves uniform error O(Lip/m) preserving these symmetries. Indeed convolve with the normalized fourth power of sin(rt/2)/sin(t/2), r=floor(m/2)+1. Its integral before normalization is of order r³ by bounding the ratio by min(r,π/|t|) and using |t|≤1/r for the lower bound. Its normalized absolute first moment on [−π,π] is O(1/r). Cosine polynomials convert back to S, proving sufficiency.

## Explicit adversaries

Write d=m for labels or floor(m/2) for votes alone. In coordinate u=x or u=x² respectively take nodes

    0,   δ=1/(16d²),   i²/d² for i=1,…,d.

Use signed weights proportional to reciprocal products of differences from all other nodes, normalized to +1 at zero. These annihilate every power through d by comparing leading coefficients of Lagrange interpolation. Split by sign and normalize both sides by the same mass. At node i²/d² the absolute weight is

    [δ/(i²/d²−δ)] · 2(d!)²/((d−i)!(d+i)!) ≤ 2/(15i²).

The δ node is negative, hence the positive mass before normalization is ≤1+4/15. Its law places at least 15/19 on zero. Its majority error is at least 15/38. The negative law has advantages ≥δ with labels or ≥√δ without. Once H times this squared minimum is at least four its error is ≤exp(−2). The gap exceeds 1/4. This proves necessity, including the zero-information case d=0 by direct endpoints. It also reverses whether a batch priced at 0.2 units of a unit mistake is worth buying relative to a blind equal-prior guess. Strictly interior support is possible for these finite separations by a sufficiently small affine contraction of u into (0,1) preserving matched moments.

## Check

Python3.13.12 -B offline.py reproduces first.txt. Exact rational panel probabilities and majority tails at six adversarial pairs. At m=2 labeled, a law on 0 and 1/4 with weights 45/49 and 4/49 matches the first two moments of a law on 1/64 and 1 with weights 1024/1029 and 5/1029. Their majority errors at H=16385 are about 0.459184 and 0.022628. Without labels at m=2 even H=65 gives 0.468750 versus 0.019886. Labeled first-vote errors agree. Charged 144244 terms including replay. Inference unknown. Next replace perfect calibration knowledge by finite independent tasks.
