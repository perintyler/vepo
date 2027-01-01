# Resolving the two-schedule tie

Saved 66b4bcda957573143e99c7c797dc681fef42260ab61777100a2c73c9a967da24, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence de7e9cf9821a754bcba8a00f49b820997a242ace76c46f133a77f87d06779c07. In F407 set n=log₂ L, u=log₂ n and W=n−n/u+κ n/u²+o(n/u²). For fixed real κ the optimal unrestricted two-wave capacity divided by L equals

    n/2 − n/u + (n/u²) max{(κ+log₂ e)/2, κ+ln 2} + o(n/u²).

The asymptotic crossover is at κ=log₂ e−2 ln 2≈0.0564. This third-order result refines the F402 integer-layer analogue of [bounded separating systems](https://www.sciencedirect.com/science/article/pii/S0166218X19304974). The difference is small and higher terms can dominate at finite budgets.

## Small branch

Any competitive small second width b satisfies b∼n/u by F407. Write t for its last complete layer and X=C/L. Since b=o(n), t/b→∞ by the binomial inequalities. In this range

    n/b = log₂(t/b) + log₂ e + o(1),    X = (1+o(1)) b/t.

For the first formula use n between log₂ binom(b+t,b+1) and the analogous value at t+1. The product bounds first give log(t/b)=O(n/b), so the extra factor for choosing b+1 instead of b costs O(log(t/b))=o(b) in log count. Expanding the product of b consecutive factors with log factorial gives error O(b²/t+log b)=o(b). The second formula is the neighboring ratio bound of F406. Thus X=e·2^(−n/b)(1+o(1)).

With a=W−b we need nX≥1−o(1). Otherwise the capacity of all words through degree two is at most (1−γ)nL/2 on a subsequence for some γ>0. To reach (1−o(1))nL/2 words then needs Ω(nL) of degree at least three, but O(n C)=o(nL) can cost below two and the pooled budget is at most (1+o(1))nL. Hence b≥n/u−(log₂ e+o(1))n/u². Since X=n^(−1+o(1)), the bound a/2+O(nX) gives the proposed small-branch correction. For the reverse take b nearest n/(u+log₂ e−γ) for any fixed γ>0. Then nX→2^γ and the degree-two formula applies. Let γ decrease to zero after taking limits.

## Large branch

F407 reduces the calculation with error O(log n) in normalized count to maximizing n times

    (1−s+κs²−x/H(x)) min(1,(1+x)/2),

up to o(ns²), with s=1/u and H as in F407. The only relevant region on this branch is x→1. On the left write y=x−1. Expansion gives 1/2−s+κs²+(−s+κs²)y/2−y²/(16 ln 2)+O(|y|³). The strictly concave local maximum lies at y=−4(ln 2)s+O(s²) and has correction κ+ln 2. The right side decreases. Rounding the desired b=n x/H(x) to an integer costs only O(1) in the approximating expression. Sol tie408 independently verified this expansion.

## Checks and limitation

Python3.13.12 -B offline.py reproduces first.txt. Exact counts for one small and up to nine large candidate schedules per parameter choice. At κ=0 all sampled budgets through n=8192 still favor a tested large allocation over the tested small one, opposite to the eventual branch order. This illustrates slow convergence, and the sampled schedules do not certify the finite optimum. At κ=±0.5 the corresponding branch predictions match. 3342 guarded comparisons with replay. Inference unknown. Next account for the number of actions workers must actually evaluate.
