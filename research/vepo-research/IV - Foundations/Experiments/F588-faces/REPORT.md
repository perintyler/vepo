# Adaptive expectations still need exponentially many measurements

Saved a5b72af9cf9de0262daf3da8d8404d04566e2ddc07d6da04543efe14a954b9e6, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 6508d515ddc3d68461997b508defc39f1b57c60d39a95eac8044eca67254ae2c.

On the full hit cube, require exact minimization of |S|/m+5 Pr(R∩S empty) at every strictly positive distribution. Ask for arbitrary scalar linear expectations chosen adaptively with exact real answers. Let k=floor((m−1)/2) and L=binom(m,k)+binom(m,k+1). Every such method requires at least L−1 measurements in worst case. This includes worst expected cost for jointly measurable randomized methods with probability-one pointwise correctness. The largest possible family of tied optimal actions at an interior law has exactly L members. These claims leave a gap up to 2^m−1 for measurement complexity.

## An exposed family

Mix mass β=1/(10m) of the uniform cube, mass a=1/(5m)−β/2^(k+1) on each singleton, and put the rest on ∅. At selection size j the next increment is 1/m−5(a+β/2^(j+1)), strictly increasing across zero at j=k. Thus exactly the two central layers tie.

For every interior prior the marginal cost of adding i strictly increases on enlarging a set not containing i. A hit set of i and any newly included site contributes a strict difference. Two nested minimizers differing by two or more elements would require a nonnegative first increment for i and a nonpositive last increment for that same i, impossible. Therefore at most two members lie on any full chain. The expected number on a random permutation chain is the sum of reciprocal layer sizes over tied actions. Filling the two largest layers first maximizes the count subject to sum ≤2. This recovers the two-layer [Sperner bound](https://arxiv.org/pdf/1506.00864) in this setting.

## Information on a face

By Boolean inclusion rank as in F587, the L−1 loss differences from one fixed tied action have independent gradients within the probability hyperplane. Indeed the miss vectors are a basis and the empty-selection vector is the constant. A shorter transcript at the tie has a direction in its kernel changing some contrast. Both small signed displacements preserve all answers, including adaptive choices by induction. No one reported choice can be optimal for both.

Sol supplied the following strengthening. Let V be the span of the L−1 tangent gradients. In every short transcript choose any unit vector v in V annihilated by all observed linear forms. For each tied action i the maximum absolute directional derivative over contrasts with i is uniformly bounded below by a positive b, by compactness and spanning. Fix a displacement length small enough to stay interior near the tie. In an open neighborhood make all within-family gaps smaller than half this length times b, with all outside choices strictly worse. Every short transcript reaching this neighborhood has a relatively open set in its affine fiber where its proposed choice is strictly wrong, by choosing the appropriate sign of displacement.

Draw an input with positive density in the simplex and fix the random seed. Conditional on almost every finite transcript the input has positive density relative to its interior affine fiber. This follows successively by linear slicing, since the next linear form is fixed on the preceding fiber. Redundant observations give the same fiber. A positive chance of short transcripts touching the neighborhood would therefore give positive error. Fubini and pointwise probability-one correctness rule it out. Almost every input in the neighborhood requires L−1 observations almost surely. This does not address bounded error or finite precision.

Python3.13.12 -B offline.py checks exact positive rational priors through m=8, including 126 tied choices with 125 independent contrasts there. Full modular row rank certifies rational rank. 1273800 inclusive units. Inference unknown. Next ask what property of allowed hit sets reduces interaction order.
