# Two natural rankings can spend linear work where constant work suffices

Independent fair absence bits determine compatibility by a monotone Boolean function. Reveal coordinates at unit cost, stopping only when all completions agree. Two rules choose the largest conditional influence (the probability that flipping a bit changes the answer) or the largest number of nonzero multilinear terms containing a bit. Recompute after each observation. Both rules can lose a linear factor in input length or in log rank, under every tie policy. Both can also give zero chance of resolving a first wave where a different batch succeeds with probability tending to one.

[Blanc, Lange and Tan](https://arxiv.org/pdf/1911.07375) study most-influential splits for approximate decision tree induction and size. Here the objective is expected query count for exact evaluation, with all bits distributed independently. Sol influence298 supplied a separate example using majority and rare wide conjunctions giving an unbounded loss. Constant-size alternatives and a biased threshold sharpen the result.

## Construction

Let n≥16 be a multiple of eight. Accept when either at least n/4 of the n main bits are one, or both bits in any of b disjoint extra pairs are one. Take b least such that (3/4)^b≤1/n². Call the threshold H. An exact strategy tests pairs until one succeeds, checking the second bit of a pair only after its first succeeds. Test H if all pairs fail. This costs in expectation at most

    6(1−(3/4)^b) + n(3/4)^b ≤ 6+1/n.

Suppose fewer than n/8 main bits and no other bits have been read. The remaining threshold needs l ones among m bits, with 1<l and l/m≤2/7. For an OR of independent components, divide each bit's influence by the common probability the OR fails. The result is its within-component influence divided by that component's failure probability. For either bit of a pair this ratio is 2/3. For a main bit it is

    2 binom(m−1,l−1) / Σ_{j=0}^{l−1} binom(m,j).

Bounding the denominator by its last term times 1/(1−(l−1)/(m−l+2)) gives a ratio at least 2(1−2l/m)>2/3. Hence influence ranking cannot leave the main block in the first n/8 probes.

The threshold polynomial has nonzero coefficients exactly on subsets of size at least l, by alternating binomial summation giving (−1)^(j−l) binom(j−1,l−1) at size j≥l. Write R for the number of these subsets and I for the number containing one fixed main bit. Then 2I=R+binom(m−1,l−1)>R+1. Expansion of the complement product for the OR gives 2^b I terms containing that bit and 2^(b−1)(R+1) terms containing a specified pair bit. Again the first n/8 probes all go to main bits whatever their answers. No such prefix decides the function. Initial rank is 2^b(R+1)−1 at m=n,l=n/4, so its logarithm is Θ(n). Total input length is n+O(log n).

For batch size h≤n/8 neither threshold result can be established. A complete pair of ones is necessary and sufficient for a decision. Hence the best fixed batch succeeds with probability 1−(3/4)^min(b,floor(h/2)) by testing whole pairs. Top-ranked batches such as h=n/8 touch only main bits and always leave both outcomes possible. This is a sharp failure of single-bit scores as a guide to spending a fixed parallel budget.

## Controls

Run python3.13 -B check.py. Direct polynomial, influence and two-query batch controls at n=8 and up to three auxiliary groups, plus binomial checks of every main-only residual needed for the induction at powers of two 16 through 1024. Replacing each pair with one direct bit preserves the misleading polynomial ordering but reverses the influence ordering. At n=1024 both ranks force at least 128 probes, the simple upper bound is 6.000769 rounded, and the best 128-bit batch succeeds with probability above 0.999999. 527300 units. Inference unknown. Saved 20ffd1dec5291017ce9c4dd290c67da9d32d3cc65519053f653b38244d393e29, base d6036f206787580a4b0f6d8548b43e1579589ecf. EVIDENCE.sha256 digest e7df17bbc47bd7a505fa71ecc5753ca8ef8766605019c9c1fed3524c570e5534.

The output is strongly biased toward acceptance. Next test whether exact balance prevents the gap and derive a constructive batch planner from completion probabilities.
