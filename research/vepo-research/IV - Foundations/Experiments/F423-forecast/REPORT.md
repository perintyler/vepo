# How much future co-edit information buys a wave?

Saved e834a50666ba34435ccfd0cf2e4f54222eb27c30a38e85c01499c6e62a633c46, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 915d3f799b1813cbcb9295c307416f24970f0ee1124b6660d2dde59b91cf5a7f. Place 3m distinct sites before transactions arrive, width 3d in F420 with d even ≥m+2. An unknown partition groups the sites into m three-site additions. The union must be recoverable. Writes require exclusive records as in F421. An informed adviser can choose one of M precomputed layouts. For 1≤w≤17/9 the minimum log₂ M guaranteeing mean write waves ≤w for every partition equals

    m I(w) + O(log m),    I(w)=sup_(0<t≤1) [w log₂ t − log₂((2t+6t²+t³)/9)].

At one wave this costs log₂(9/2)≈2.17 bits per transaction. This is an existence bound for an adviser who knows the plan. It leaves open how expensive it is to obtain that information. Compare [advice complexity and covering arguments](https://arxiv.org/abs/1408.7033).

## Proof

Any admissible placement uses at most three groups by the F422 forest cost bound (4d−3>3d). Thus group colors lower bound each transaction's waves by its maximum color count. Conversely any balanced coloring fits three left groups, whose outside addresses are disjoint, so this count is attained. For any group colors the expected maximum under uniform random triples is two plus the monochromatic probability minus the three-color probability. At fixed total, balancing minimizes Σ binom(n_i,3) and maximizes n_1 n_2 n_3. Hence balanced coloring minimizes expected waves. Its mean tends to 17/9.

For any fixed coloring of proportions p under a uniform partition, randomly order sites and cut consecutive triples. The color string has the iid p law conditioned on the prescribed totals, an event of probability at least inverse polynomial by the multinomial formula. For iid colors and maximum occupancy X,

    E[t^X]=t²+6(t−t²)p_1p_2p_3+(t³−t²)Σ p_i³.

For 0<t≤1 the maximum occurs at uniform p. Exponential Markov and conditioning thus bound the covered fraction by poly(m)·2^(−mI(w)). Sol forecast423 independently gave this argument.

For any fixed partition the probability that a uniform balanced coloring meets the goal is at least 2^(−mI(w))/poly(m). Indeed start with iid uniform colors. For an interior w tilt the 27 ordered patterns with probabilities proportional to t^X to obtain mean w. This tilt's divergence in bits from uniform patterns is I(w), by differentiating the log moment polynomial. Approximate the pattern counts by rounding down equally within each occupancy class, leaving O(1) unused triples. Each complete class is color symmetric, and leftover triples can use all three colors, preserving exact balance without exceeding the target. The multinomial probability of this type has the claimed lower bound. At w=1 use just the six rainbow patterns and at 17/9 use the untilted law with the same rounding. Conditioning on balance only helps for this event. Independent balanced layouts then cover all partitions by a union bound using an additional factor of order log((3m)!), polynomial in m.

## Finite exception and evidence

At m=3, w=4/3, colors (3,3,3) require three rainbow triples because a single nonrainbow cannot preserve balance. Their covered fraction is 9/70. Counts (4,3,2) allow two rainbows plus one unbalanced triple and cover 9/35. Thus minimizing the mean can halve the probability of meeting a deadline. Python3.13.12 -B offline.py reproduces first.txt. Exact dynamic programming over color counts and total waves through m=13. 783000 units with replay. Inference unknown. Next price discovery when pairwise co-edit questions are the only information available.
