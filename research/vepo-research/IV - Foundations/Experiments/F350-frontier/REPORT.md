# Joint price of missing information and parallel deadlines

Saved 017e3d52cd8026593a0dfaf9e33f8126035c4c5f572ccc6bcb3379d12c7c746b, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence e0ae798095b2eab26d394476033d1124246a9b9ec8253c3784e80499d95d7a05. This is an application of finite minimax and risk-set comparison. See [Torgersen on comparison of experiments](https://www.cambridge.org/core/books/abs/comparison-of-statistical-experiments/preface/96468C12284FF301F64B262B15DF62CE). Here we change the feasible actions with the observation experiment held fixed.

## Conversion lemma

Finite outcomes, finite policy sets B⊆A with bounded losses, unknown workload law p in K. A policy can itself be an adaptive protocol. Let L(p,a) be expected loss and v_A(p)=min_A L(p,a), similarly v_B. Define

    D(K)=sup_(p in K) [v_B(p)−v_A(p)].

The smallest uniform conversion penalty, allowing the converter to see an action a in A and return a randomized B without knowing p, equals D(conv K). Indeed

    max_a min_(q in ΔB) sup_(p in K) [L(p,q)−L(p,a)]
      = max_a sup_(p in conv K) [v_B(p)−L(p,a)].

Linearity allows closing and convexifying K before applying minimax. The remaining maxima commute. Sol convert350 independently verified the argument.

Given any training signal depending on p, let R_A and R_B denote minimax expected excess over v_A, with the indicated action set. The future row is conditionally independent of training given p. For convex K,

    max(R_A,D(K)) ≤ R_B ≤ R_A+D(K).

The converter applies pointwise after learning. Lower bounds follow by inclusion and the informed optimum. Both sides are tight. With no information, symmetric binary prediction and a single allowed constant prediction give R_B=D=1, R_A=1/2. For the sum example take binary prediction loss scaled by 1/2 and offer in B both predictions with extra cost 1/4, in A also their cheaper versions. Then R_A=D=1/4 and R_B=1/2. Private coins matter. A deterministic converter may have to pay one to replace a perfect action by a fixed binary guess, while mixing pays half.

Convexity is substantive. Sol's counterexample has outcomes (J,π(J)) for uniform J on n labels and an unknown fixed permutation π. Policies in B predict the second label after seeing the first. A adds an always-correct action. For each individual law D=0, but the uniform mixture over permutations forces every prediction to pay 1−1/n. The conversion penalty approaches one.

## Capacity law

Apply the lemma to a two-success gate on n checks, N≥1 complete iid historical rows, b adaptive rounds of P workers, n−1 distinct inspections. The benchmark knows the law and has unrestricted rounds. All populations are allowed. Let

    I(N)=1/√N + min(1/n, √(log n/N)).

Let S=0 for b≥n−1. When ceil((n−1)/P)≤b<n−1 put T=1+floor((bP−(n−1))/(P−1)), l=max(0,n−1−(b−1)P), and

    S=(l−1)_+/n + 1/(nT).

Then R_B=Θ(I(N)+S) by F343 and F347. The two contributions need not be maximized on the same workload. One can implement the conversion without estimating the best constrained policy. Learn a sequential plan using the F343 strategies. Apply the random prefix, connector and residue procedure of F347 independently after learning, retaining its worst-law expected bound. The empirical deterministic repair in F348 by itself does not inherit this argument, since it chooses cheap connections from data.

For a fixed throughput target, this identifies when more histories cannot compensate for a deadline. In particular adding workers has no order-level statistical benefit once S is much smaller than I, although it can still save time. At one round for n≥3 the scheduling penalty alone is exactly 1/2. For a target tree with root o choose any neighbor v. Randomize the fixed omission equally between o and v. Only singleton o and pairs outside the tree can incur a positive increment. None costs more than 1/2, since the pair ov is already a tree edge. Conversely take a missing edge ow of a tree not centered as a star at o and put equal mass on singleton o and pair ow. The target is perfect and every fixed omission costs at least 1/2. A deterministic converter which must work for all laws incurs one on at least one of those rows.

## Checks

Python3.13 -B bounded.py reproduces second.txt. Every fixed-root labeled tree through six checked for the star certificate. All deterministic predictions on up to five labels tested against the permutation prior. First offline.py reached its guard during the last permutation batch after trees through seven. Raw outputs retained. Conservative charge 860000+2·410586 within 1800000. Inference unknown. Next ask how a nonadaptive batch compares to adaptive planning at all thresholds via the fractional covers of resolved states.
