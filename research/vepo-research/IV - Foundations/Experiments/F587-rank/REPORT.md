# When exact optimization requires distribution recovery

Saved a5b72af9cf9de0262daf3da8d8404d04566e2ddc07d6da04543efe14a954b9e6, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 452f89aabdb84daf3f178e40943cf5f532307c756482d1b5f16a45508817da56.

Let C be a known family of possible hit sets on m sites containing ∅ and every singleton. The distribution p on C is unknown. Observe exact expectations of any fixed finite list of real statistics including the constant. A single named selection S minimizing

    |S|/m + 5 P(R∩S empty)

can be recovered uniformly over all distributions if and only if the observation matrix, statistics by outcomes, has full column rank. Even randomization with zero expected regret or restriction to full-support priors cannot weaken necessity. This is an offline specialization of the loss-difference criterion in [partial monitoring](https://proceedings.mlr.press/v19/bartok11a/bartok11a.pdf). The key structural property is that all adjacent action contrasts are exposed by genuine decision boundaries.

## Proof

Full rank identifies p. Otherwise take a nonzero null direction h. It sums to zero. The vectors f_S(R)=1[R∩S empty] span all functions on C since complementing S gives rows of the Boolean inclusion matrix, triangular with diagonal one on the full cube. Restriction preserves column independence. As f_empty·h=0 some adjacent S,S∪{i} on a path out from the empty selection have distinct slopes along h.

Start with singleton probabilities 3/(10m) for S, 1/(5m) for i, and 1/(10m) elsewhere. Put all remaining probability on ∅. The objective is additive plus a constant. Exactly the two adjacent choices tie for minimum. Give every permitted larger hit set a small positive mass taken from ∅. Reduce singleton i by the total new mass hitting i but not S and return the reduction to ∅. This preserves the tie because the two choices differ only on those events. For sufficiently small perturbations all probabilities are positive and all other choices retain strict gaps. Now p±εh preserve the data and remain interior, but each has a different unique minimizer. Sol independently recovered the perturbation.

For the full cube, any proper subset of the complete monomial basis fails. In particular even all (m−1)-way marginals are insufficient. This says nothing about a fixed positive regret guarantee and uses nonadaptive linear observations. When a singleton is missing the condition can be too strong. On {∅,{1},{1,2}} the empty probability alone suffices because site 1 dominates site 2. Choose site 1 exactly when the empty mass is below 0.9, allowing either at equality.

Python3.13.12 -B offline.py constructs rational opposite full-support winners for every nonempty parity direction on subcubes through m=4, checks equality through one less than its degree, and tests the missing-singleton model on a rational grid. 1200000 inclusive units. Inference unknown. Next allow adaptive linear measurements.
