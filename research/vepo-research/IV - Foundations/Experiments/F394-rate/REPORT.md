# Sharp cost of a universal library for diagnostic replacement

Saved 99e7a9fe9475a2849873654cc97027738536dbef04611c16ce4a6827c1348bc7, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence b91a1df7a183b738ec19369887ff324e4551db87f8c170fe57620864b59121ce. Fix n≥3 software regimes, n original readings and n+1 replacement readings. Choose a library of finite [0,1] reward matrices **before** knowing the two channels. For each matrix allow arbitrary prior search after seeing them. Report the maximum observed drop in optimal expected reward from A to B. The smallest library size guaranteeing additive error ≤ε uniformly is

    Θ_n(ε^(−n(n−2))) as ε tends to zero.

This holds even with unbounded finite action counts per matrix. The hard instances have strictly positive channel entries uniformly bounded below for each n. This prices fixed tests of [statistical deficiency](https://arxiv.org/pdf/1402.4884), distinct from the number of actions in an adaptive witness or one-sided zero testing (F393). No claim of historical priority.

## Upper bound

Keep at most n actions used on A and duplicate to n, as in F391. Subtract row minima and absorb row ranges into prior weights. Renormalization can only amplify a positive gap. Ignore zero-range rows by assigning them zero prior and arbitrary normalized rewards. Each row now has specified minimum zero and maximum one in some positions with n−2 free entries. A mesh of spacing ε/2 on the free entries over all finitely many position choices works, since both optimal values are individually 1-Lipschitz in maximum entry error. Include a constant task if desired.

## A full-dimensional family of hard instances

Let J denote all ones. Choose U in a small closed box near J−I with zero diagonal, entries one on cyclic successors and all remaining n(n−2) free entries strictly between zero and one. Use a nonempty interior in these free coordinates. For i=1..n take columns c_i of C with

    Cᵀ U = 2J−I.

At J−I the solution is I+J/(n−1), so C stays positive and invertible. Add center column c_0 equal to their average. Let p be the row sums of this augmented matrix divided by their grand total. Normalize the augmented matrix by rows to obtain B. Thus w_i=diag(p) B_i for B column i is c_i divided by the grand total. Under p and U every action ties at the center, and all except action i maximize at i>0.

Let K choose uniformly on these maximizing actions. Set A=BK+tR where each row of R has +1 at its successor and −1 at its diagonal. Choose t=1/(2n(n+1)). The center alone contributes 1/(n(n+1)) per entry of BK. Thus A is positive. The simulator K bounds the gap by t. Using U and p, playing the original reading as action gives exactly t advantage over B, so this bound is tight.

## Rigidity of a nearly optimal decision

Suppose a library matrix at prior q achieves gap ≥t−ε. Choose one maximizing action per A reading and call those selected columns D_j, allowing duplicates for now. Put X=diag(q)D. The loss shortfall decomposes exactly into two nonnegative terms,

    t(1−⟨R,X⟩) + Σ_i [best B payoff contribution at i − Σ_j K_ij B_iᵀ X_j].

The best is over the entire library matrix at this prior. Hence every supported action of K is within O_n(ε) of optimal at each associated reading, even against unused actions.

For each pair j,k, the center and columns i outside {j,k} give n−1 independent near-ties of B_iᵀ(X_j−X_k). Independence follows by the basis property and the center average. Their common perpendicular is spanned by diag(p)(U_j−U_k). Thus X_j−X_k is a scalar multiple of this vector up to O_n(ε), by a uniformly bounded inverse on the span. For each triangle the corresponding two differences are linearly independent by invertibility of U and positivity of p. Adding differences around the triangle forces the three scalars equal up to O_n(ε). Consequently there is a single scalar for all pairs. All conditioning constants are uniform by compactness, with n fixed.

The first shortfall term gives ⟨R,X⟩=1+O_n(ε), so the scalar equals one up to O_n(ε). Each row successor-minus-diagonal in X is within O_n(ε) of q on that row since all individual deficits are nonnegative. Hence q=p+O_n(ε). Row ranges and [0,1] bounds now give D=U+O_n(ε), with the reading labels fixing the orientation. Sol rate394 independently verified selected-action rigidity.

## Why adding unused actions cannot remove the cost

Suppose one matrix also works for a nearby target V in the box, possibly at a different prior and with different selected actions E. At U each E_j is available. For every i supporting j under K the full-menu shortfall bound gives

    w_i(U)ᵀ (V_j−U_j) ≤ O_n(ε),

using q close to p and E close to V. Reversing the targets gives the opposite inequality with w_i(V). All w_i vary Lipschitzly on the box. Writing δ for maximum entry distance between targets bounds the absolute left side by O_n(ε+δ²). For each j the center and all i≠j span the whole space with bounded inverse. Hence δ ≤ C_n(ε+δ²). Shrink the original box to diameter below 1/(2C_n), keeping positive volume and the previously valid constants. Then δ ≤ 2C_n ε. One library matrix therefore covers at most one point of a sufficiently separated ε-grid in this box, proving the lower bound even if the matrix has arbitrarily many columns.

## Finite evidence

Run offline.py with Python3.13.12 -B -P and PYTHONPATH pointing at saved research/foundations. The n=3..6 rational constructions verify positivity and tie-system ranks n²−n−1. F391 independently recovered prescribed loss, prior and reward matrix at n=3,4, with zero identity control. 248736 units and ten bounded solves including replay. Inference unknown. Next separate the cost of merely detecting a consequential loss from the cost of estimating it accurately.
