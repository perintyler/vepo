# One feedback bit breaks first-wave symmetry

After verified Round 11 (657990ceadce5968704ff5e2390d5dab4ce9852c95780499720901c2f6a8186b), resolve Possibility's remaining finite comparison. Four tasks, eight attempts, a fixed first length a, workers iid from one distribution within each wave. A single bit about the first list selects either of two second distributions. All four tasks must be attempted.

A biased first wave beats **every** uniform first-wave strategy even allowing arbitrary real second distributions. As in Possibility, let one worker draw equally between two tasks. Report which. The other seven sample uniformly on the remaining three. This succeeds with probability 1−3(2/3)^7+3(1/3)^7=602/729. We do not optimize over all biased strategies.

## Finite upper proof

For fixed decoders the best message depends only on the missed subset. Random bits or permutations of the first list cannot improve the maximum. To bound an arbitrary second law q, take n≥8−a independent draws from q. Sample 8−a distinct indices uniformly. Unconditionally their labels are iid q. Conditional on counts t₁,…,t₄, their multiset is hypergeometric. Therefore the weighted contribution on a whole assigned class of missed sets is bounded by the maximum over these integer vectors summing to n. Use the original history probabilities as weights. The argument is a finite polynomial envelope, related to [Bernstein polynomials](https://mathworld.wolfram.com/BernsteinPolynomial.html). The urn construction comes directly from the released comparison.

For each count vector, inclusion-exclusion on the missed indices U gives the numerator

    Σ_{S⊆U} (−1)^|S| binom(n−Σ_{i∈S} tᵢ, 8−a).

Divide by binom(n,8−a). For a=2 there are ten possible missed masks. Assign each to one of two arms and maximize each class separately, then add and maximize over assignments. One-arm classes collapse from 1,024 to 90 under label permutations. This avoids the quadratic cost of count-vector pairs when raising n. Empty classes are included. Independent Sol finite_check verified the unconditional weighting and real-parameter validity. Direct paired enumeration agrees at n=6 and n=14. At n=14 the bound 6659/8008 reproduces Possibility. Raising to 24 gives **36549/46816**, now strictly below 602/729.

For a=3..8 paired bounds at n=14 are respectively 26097/32032, 6385/8008, 675/832, 10687/13312, 3003/4096, 5103/8192. All suffice. For a=0 the finite envelope still fails. Direct equalization gives optimum 5103/8192 for eight uniform draws on four tasks. For a=1 the required triple is uniform among four possibilities. A specified triple has a unique best decoder, uniform on just that triple. Wasted mass strictly reduces attainable success. Conditioning on all other draws and the number assigned to any pair of required tasks, averaging their two probabilities maximizes the chance both occur. Strict improvement occurs with positive probability for unequal positive entries when all other tasks can also be covered. This also proves the a=0 assertion. Compare [Anceaume et al.](https://arxiv.org/abs/1504.03878). With two decoder arms the four distinct maximizing triples cannot all be served. Continuity on a compact product of simplices gives strict inequality at the optimum. This proves the comparison for every split.

Python 3.13.12, clean Vepo 2bb27f6, unchanged 118671d3c3d9573e8e4b50c4c858b9649d3e8da6f63f0512aa17f8ec3456f538 on d6036f206787580a4b0f6d8548b43e1579589ecf. In this folder run with assertions and pipe failure propagation

    python3.13 -B book.py | diff - result.txt

9,213 latent vectors and 522,562 scored arm-class or paired-vector steps. Timing and inference costs unknown. Next compare the gain from nonuniform assignment to the effect of shared task evidence. No statement about actual agent productivity.

Evidence manifest SHA-256 c00a3f40285b11c32c74e8cc9cbd43d4a0f6eeeafaa051bfe13cb12309f68fd6.
