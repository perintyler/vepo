# The price of a hard limit on feedback

Saved 4213655a78c704761a3a3e515ec03479850664165a062eb55b36bf2ae8b0e48d, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 75eb5ee77d0f69dd2a32e1c0d40f8cfbb87ea6066be784013f927b0cda56e4b4. Adopt all F483 assumptions. Allow at most b batches for fixed b≥2 with arbitrary nonnegative sizes based on earlier batches. Put A=σ/√D, r=2^(1−b), d₀=T. Define

    c_j = 2^(1−j) − 2r
    d_j = A √(c_j d_{j−1} ln T)       (1≤j≤b−2)
    H   = A √((2−2r) d_{b−2} ln T).

The optimal expected excess over perfect placement is

    T/D + (1+o(1)) H/D.

Thus H has order T^r (ln T)^(1−r). This is a fixed-depth statement. The successive square roots and early margins have close antecedents in [Bartroff's boundary-crossing problem](https://arxiv.org/abs/1105.2322) and [his i.i.d. test, Theorem 2.2](https://jaybartroff.com/research/simple_AOS.pdf). The difference examined here is a hard final batch, whose very low allowable frequency determines the final margin. No novelty claim. This result transfers to the finite placement problem via F482's two-sided regret comparison, even though exact optimization over all finite layouts is unnecessary.

## Tail estimates

Let X be posterior log odds signed toward the true world, s=|X|. Conditional on truth and past, a batch of m adds a sum of m independent increments with mean D and variance σ² per observation. When m is at least a fixed positive power of T and O(T), a deviation u√ln T in standard deviations for fixed u>0 has probability T^(−u²/2+o(1)) on either side, uniformly. Upper by binomial divergence, lower by Stirling on the next √(m/ln T) lattice points as in F483. A further O(1) standard deviations does not affect that exponent. The expected positive excess beyond such a margin is at most √m T^(−u²/2+o(1)). For example apply the exponential moment bound at tilt u√ln T/(σ√m) and integrate its exponential decay beyond the threshold. These upper estimates also hold for m≥(ln T)^5 by the same Taylor expansion.

## Lower bound

Consider policies with objective ≤T/D+O(H), padding stopped histories with zero batches. Write X_j,s_j at the jth boundary. The terminal Bayes error bound gives E exp(T−s_b)=O(T). Therefore E(T−s_b)₊=O(ln T) by integrating the exponential tail. Given s the probability of the wrong sign is 1/(1+exp s), so replacing s_b by X_b adds O(1) to this bound. By drift, E X_b=E X₀ + D E N ≤ T+O(H), with N total workers. It follows that

    E(X_j−T)₊ ≤ E(X_b−T)₊ = O(H)   for every j.

This uses conditional Jensen and nonnegative conditional drift in the filtration including truth. In addition, a lower bound on any of these overshoots gives the same lower bound on D E N−T up to O(ln T).

### The last batch forces high confidence before it starts

Claim P(s_{b−1}≤T−4 ln T)=O(H/T). On the stated event condition on the transcript and final width m. For s≤δT, the overlap estimate in F483 forces m>(1+η)T/D or conditional scaled error at least T⁴, taking δ,η>0 small enough that δ+(1+η)I/D<1. In the former case the currently leading world has posterior probability at least half. Its conditional expected overshoot is at least ηT by Jensen. For δT<s≤T−4 ln T, F483's minority bound forces m>(1−δ/2)T/D or scaled error at least a constant times T⁴. In the former case expected overshoot under the leader is at least δT/2. Integrating and using the overshoot and error budgets proves the claim.

### Early batches must leave room

For each j≤b−2 with probability tending to one, T−s_j≥(1−o(1))d_j, in the sense of every fixed relative slack. Initially T−s₀=T−O(1). Suppose by induction the incoming gap g=T−s is at least a constant times d_{j−1}. Write a=2^(1−j), so d_{j−1} has power a in T. For fixed small ε>0 one must have, except on a vanishing set,

    Dm ≤ g − (1−ε) A √(c_j g ln T).

Indeed, under the current leader (weight ≥1/2) a violation incurs expected positive overshoot much larger than H. Evaluate at the smallest violating integer m, since adding observations only increases expected positive overshoot by Jensen. At that m the probability of overshooting by at least √g is at least T^(−(1−ε)² c_j/2+o(1)). Multiplication by √g gives power at least a/2−(1−ε)² c_j/2>r, uniformly. The overshoot budget proves necessity. Under the displayed restriction the absolute odds after the batch are at most s+Dm+o_P(√(g ln T)) by the triangle inequality and variance O(g), in either world. This propagates the gap bound by taking arbitrarily small fixed slacks a finite number of times.

### The penultimate batch must aim past the target

Now g≥(1−o(1))d_{b−2} with high probability. Except on a vanishing set the chosen width satisfies

    Dm ≥ g + (1−ε) A √((2−2r) g ln T).

Otherwise under the current leader there is probability at least T^(−(1−ε)²(1−r)+o(1)) of ending below T−4 ln T in the leader's direction. For Dm<g/2 use concentration. For Dm≥g/2 the required lower deviation in standard units is largest at the upper endpoint of the violating range, giving the claim by the tail estimates. Going below the negative threshold has exponentially small probability by the likelihood identity E exp(−increment)=1 under the leader. The remaining probability dominates H/T, contradicting the last-batch claim for any nonvanishing fraction of such histories.

Here the leading constant requires retaining both worlds. Conditional on the transcript E X_{b−2}=s−2s/(1+exp s)≥s−O(1). Thus Jensen gives conditional expected overshoot at least Dm−g−O(1). Integrating on the good histories yields (1−o(1))H. This proves the lower bound.

## Construction

Inflate all square-root margins by 1+ε. Stop at s≥T. While active let g=T−s. For the first b−2 batches choose mean progress g minus the inflated early margin rounded to a feasible sample size, skipping when g≤(ln T)^6. The first such batch uses Θ(T) samples. With probability 1−exp(−Ω(T)) the sign is correct at all boundaries thereafter, by a union bound on the true signed walk over all counts between this first width and the O(T) total cap. For the very first batch the sign costs at most a bounded shift. For b=2 use F483 directly.

Set stopped gaps to zero. At step j the expected next gap is at most

    (1+ε) A √(c_j ln T) √(E g) + O(√(E g)+(ln T)^6),

using the conditional standard deviation and Jensen. Hence the expected remaining gap is bounded by the corresponding d_j with inflated margins times 1+o(1). Expected early positive overshoot at this step is at most O(√d_{j−1}) T^(−(1+ε)² c_j/2+o(1))=o(H) by the integrated tail estimate. A skipped batch incurs none.

At b−1 target mean g plus the inflated final margin with g in place of d_{b−2}. For small gaps ≤(ln T)^6 take mean 3(ln T)^6 instead. The conditional miss probability under the correct sign is at most T^(−(1+ε)²(1−r)+o(1)), or smaller by bounded-increment concentration in the small case. On a miss use a fresh ceil(2T/I) sample as in F483. Its expected cost is o(H) and the total scaled error is O(1). Through the penultimate batch, drift bounds the expected total sample count by T/D plus expected positive overshoot divided by D up to O(1). The final margin contribution is bounded by Jensen with the inflated d_{b−2}, plus O(√d_{b−2}+(ln T)^6). Taking ε down to zero proves the stated coefficient. Sol hierarchy484 independently supplied the upper strategy and atypical-gap control.

## Exact check and computational consequence

Python3.13.12 -B offline.py reproduces first.txt. Same symmetric surrogate as F483, h=log₂ n. For net margin z≥0 scale the value by 1+3^z. To evaluate a committed batch, propagate the previous-depth value one observation at a time by (V(z+1)+3V(z−1))/4 for z>0 and V(1)/2 at zero. Add the full price only at a possible initial decision. A large margin beyond which no new purchase pays is still traversable during a committed batch. Extend the terminal values through the maximum width before propagating. The common width cap follows from the one-batch control. Charged 1129272 state cells including replay. At h=32 exact expected costs rounded across depths one to six are 279.7202, 108.9601, 91.5679, 86.4298, 84.2705 and 83.1624 with first widths 273, 99, 75, 66, 62 and 58. At h=0 all choose zero. These finite comparisons validate the recurrence and controls, without estimating asymptotic constants. Inference unknown. Next implement exact price-aware investigation scheduling for asymmetric placement losses.
