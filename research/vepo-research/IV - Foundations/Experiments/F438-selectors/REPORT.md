# A two-question rule beats rank, and no rule saturates the separate color bound

Saved ed18fa0a1505264445eac3783d4698d18a47120b63fdae2e2b832645bc480744, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 32f0e080a29d2ca0aa2106c2e0d90edd195b9d65d015659eea75ce68edacf829. F437 deterministic transaction-local selectors with d lanes and uniform partitions. For every fixed d≥3 the asymptotic lower bound (d−1)/d nats per site is separated from the minimum by a positive constant depending only on d. At d=3 a cyclic rule costs strictly less than 0.745 nats per site in the limit, compared with more than 0.768 for rank. This compares the entropy of lane outputs. A receiver who sees raw answers can learn more.

## Construction

Give m each of the 3m sites preference c=0,1,2 and an ordering within its preference. Within a triple give each represented preference to its earliest member. If two sites prefer one lane and the third prefers another, assign the remaining lane to the loser. If all three prefer c, use c,c+1,c+2 in their order, modulo three. Each site can compute its result in one batch with two pooled tests. A asks whether an earlier same-preference partner exists. B asks whether a later same-preference partner or any partner preferring c+2 exists. If A is false use c, otherwise use c+1 if B and c+2 if not B. This follows by classifying the second partner once A has a witness.

For a site with a earlier same-preference peers the counts of partner pairs producing these three outcomes are

    binom(3m−1−a,2),   am+a(m−1−a),   am+binom(a,2).

Writing t=a/m the limiting probabilities are (1−t/3)^2, (4t−2t²)/9, (2t+t²)/9. F437 gives joint entropy per site equal in the limit to the integral of their entropy. Jensen on eight equal intervals with exact polynomial means bounds the integral above. For −ln p truncate the series in 1−p after 128 terms and bound the remainder by (1−p)^129/(129p). Rational arithmetic certifies the stated inequalities against F436's 1−ln(2)/3.

## Simultaneous obstruction

For each color sort sites by decreasing marginal probability p, breaking ties arbitrarily. Denote by q the probabilities of the earliest-in-order rule for this color. By F437, q majorizes p. With h(x)=−x ln x the function h(x)+x²/2 is concave, so Σ(h(p)−h(q))≥(Σ q²−Σ p²)/2≥Σ(q−p)²/2. The last inequality uses Σp(q−p)≥0 by summation by parts. Thus a sequence attaining the separate lower bound would have o(n) total squared discrepancy. In particular the expected normalized position of the selected member differs by o(1) from that of the earliest member in each order, by Cauchy–Schwarz and the fact that the selected-member distribution on uniform sets is p/m. This difference is nonnegative pointwise. Since a random d-set has two positions within εn with probability O_d(ε+1/n), each color must choose its earliest member with probability 1−o(1), taking ε to zero after n grows.

Consider only three orders. Every site pair has the same earlier member in at least two of the three orders. Some pair of orders agrees on at least binom(n,2)/3 pairs. If b_i counts common successors of site i, the sum over i of binom(b_i,d−1) divided by binom(n,d) is the probability the two earliest members coincide. Discrete convexity bounds it below by d/6^(d−1)−o(1). This contradicts the distinct-color requirement. The contradiction precludes any sequence approaching the lower bound. Sol selector438 independently recovered the separate d=3 floor. [Minimum entropy orientation](https://arxiv.org/pdf/0802.1237) concerns a single choice per edge. Here distinct choices on each hyperedge produce the simultaneous obstruction.

## Evidence

Python3.13.12 -B offline.py reproduces first.txt. Full triple checks of the direct allocation rule and outcome formulas up to n=72, with the exact rational comparison. Marginal entropies at 72 were 0.724610 versus 0.754485 nats. 697120 units including replay. Inference unknown. Next distinguish information in query transcripts from that in outputs, testing the two-probe decoding rule separately.
