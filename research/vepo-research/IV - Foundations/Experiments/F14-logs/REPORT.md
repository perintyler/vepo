# Recruiting from exact small-team logs

Candidates have a jointly distributed set X of productive members. Any k can be selected. Success means hitting X. All joint marginal probabilities on every subset of at most d members are known exactly, 1≤d≤k. Choices do not change X. With positive optimum and arbitrarily many candidates, the **best worst-case fraction of the distribution-aware optimum is Θ(min(1,d²/k))**. This includes randomization, mixing candidates from different teams and observing each recruited member's outcome before choosing the next.

For d=k use inclusion-exclusion. Otherwise write T_d(cos t)=cos(dt) and C=T_d((k+1)/(k−1)). For a team's productive count a, take

    g(a) = [C−T_d((k+1−2a)/(k−1))] / (C+1).

It vanishes at zero. At integers 1 through k it lies in [γ,1] for γ=(C−1)/(C+1)=tanh²(d atanh(1/√k)), of order min(1,d²/k). Compute the expected polynomial by forward differences in the binomial basis. The expectation of binom(a,j) sums all j-way intersections in the team. Maximizing this lower bound therefore achieves γ times optimal success probability. moments.py implements exact rational exhaustive selection. Under independence choose the highest k rates directly because failure probabilities multiply.

## Why mixing cannot always rescue a recruiter

Use M disjoint k-blocks, with one designated block B. Ordinary mass one produces a single productive member uniformly in B. Add rare shared events. Use nodes p_j=j²/d² for j=1,…,d and node zero. Set

    c_j = −(1/(k p_j)) product over i≠j, i≥1 of p_i/(p_i−p_j).

These are −1/k times the Lagrange basis derivatives at zero for nonzero nodes. Hence sum c_j p_j^s equals −1/k for s=1 and zero for 2≤s≤d. By direct cancellation

    |c_j| = 2d² (d!)² / [k j² (d−j)! (d+j)!] ≤ 2d²/(k j²).

Give event j mass 2|c_j|. Every ordinary block activates by independent fair coin. B activates iff c_j>0. Each member of each active block independently succeeds with probability p_j. Normalize by 1+R with R=2 sum |c_j|≤(2π²/3)d²/k.

Compare with the law with no ordinary success and every block activated fairly on these events. All-ones monomials avoiding B are unchanged. A degree-s monomial meeting B and u other blocks changes on the events by 2^(−u) sum c_j p_j^s before normalization. At degree one this exactly cancels the ordinary singleton. At higher degrees through d it vanishes. Expansion gives identical probabilities of every requested zero/one pattern across choices of B. Independent rare events across blocks would allow diversification.

For uniform hidden B any strategy catches the ordinary singleton with probability ≤1/M since it is uniform among Mk candidates. For sequential hiring, fix randomness and use the all-failure path, the only possible prefix before success. Even crediting all events gives average payoff ≤(1/M+R)/(1+R). Knowing B achieves ≥1/(1+R). Thus some law has ratio ≤1/M+R. It suffices to take M≥k/d².

## Exact interaction geometry

For any payoff f on X, the largest difference of expectations over two laws with identical order-d marginals equals twice the best uniform approximation error by multilinear polynomials of degree ≤d. Subtraction gives the upper bound. For positive error, finite LP duality gives a signed measure of unit l1 norm annihilating these polynomials and pairing with f to the error. It annihilates constants, so its positive and negative parts each have mass 1/2. Normalize them. Widths add for sums on disjoint blocks by taking products of maximizing pairs.

The multilinear coefficient on nonempty T of positive weighted matroid rank equals

    min_{i in T} weight_i · (−1)^(|T|−rank(T)) · β(M restricted to T).

Unweighted subset inversion gives the defining alternating sum of Crapo's beta invariant. Weighted rank integrates ranks restricted to value thresholds. Above the minimum weight one variable is absent. By [the beta invariant's connectivity property](https://www.math.lsu.edu/~oxley/Crapos-beta-invariant.pdf) this coefficient is nonzero exactly for connected nonloop restrictions, including a single nonloop. Thus the largest nonloop connected component size is exactly the required historical order, zero for all loops. This applies to the truncated matroid unions of F12. With r parallel classes each of size m>1, exact order is m. For uniform rank r on the same rm members it is rm.

## Scope and evidence

[Linial and Nisan](https://research.ibm.com/publications/approximate-inclusion-exclusion--1) obtained the square-root scale for estimating a fixed union from intersections. The polynomial argument is a transfer. Hardness of estimating one team's payoff alone need not prevent finding a good team. The designated-block result addresses selection even with all cross-team marginals. Compare [The Limitations of Optimization from Samples](https://scholar.harvard.edu/files/ericbalkanski/files/the-limitations-of-optimization-from-samples.pdf) under a different sampling interface. No priority claim.

Sol logs_challenge independently obtained the polynomial guarantee, suggested a weaker d⁴/k obstruction and checked the lead's construction and factorial identity. Exact checks covered 14,880 polynomial or moment comparisons, 6,074 binary marginal patterns and 14,322 binary matroid restrictions. With four hidden-block choices and (k,d)=(8,1),(16,2),(24,3), optimizing over every team allocation gave average hidden-to-known ratios .469, .715, .864. Separate independent positive control. Unknown inference costs. No real agent quality measurements.

Python 3.13.12, Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean CLI/MCP 2bb27f6. Saved ffbba5146f58f31b0f2323ba20d7db3f3f5413430689f0626462570f07e35e71 from 571b7d6aab0a3bad03e07e499dff21ce89892274d2b7bf45ee3acb2361016537. Scoped cargo fmt, native syntax and fifteen Python tests passed. No Rust tests selected. In Experiments/F14-logs verify manifest 6a9f2350c77ea24ff47c9edb2d2c1d4a0b180f3d8ee71599c07b8d9fe62af453. With pipe failure propagation run

    shasum -a 256 -c EVIDENCE.sha256
    python3.13 -B test_moments.py -v
    python3.13 -B replay.py | diff - first.txt
    python3.13 -B rank.py | diff - rank.txt

Next measure the cost of learning from finite partial episodes.
