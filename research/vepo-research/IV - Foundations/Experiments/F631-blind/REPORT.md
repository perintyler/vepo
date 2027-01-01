# Learning the clean change point costs no minimax value

Saved 73985ad44d7e951bf312e98fe50c780941b081c72436d43e572b4396f12c8edc, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 254436ab06f87fca539afa4b227bdb1b3f019d418405e3e01cc189a6a64fa5af.

F626 has a clean one-cut binary table, f≥1 disjoint wrong comparisons, k stars with 2f+1≤k≤n−f−2. Fix any positive batch allowance. The randomized worst-case probability of certifying the joint explanation family against any fixed cut and matching equals the known-cut uniform optimum in F630. The adversary chooses before the private random ordering. There is no such guarantee against an adversary that observes the coins.

## Buying information before receiving feedback

With m hidden pairs and r affordable misses, an optimal first batch can have at least m+r fresh positions. In fact optimal value given the first size b is nondecreasing up to m+r. Use a deterministic optimal policy for the uniform model and pad the last batch to fill the budget. If b<m+r, pick an extra vertex v outside the first set B. Buy it early. Retain the observation H on B alone. A revealed mate is necessarily bought on every win. If v is such a mate, simulate the original policy skipping v later, truncating any overrun, which cannot happen on a win.

Otherwise v is an unknown. A later batch must buy some unknown because 2m+r−b>m and there are at most m pending mates. The identity w of the first such choice, with deterministic tie breaking, depends only on H. Intervening queries of pending mates reveal nothing. Transpose v and w inside the unknowns and simulate on these relabeled data, supplying the already known answer when needed. Conditional on H the transposition preserves the uniform law. Every simulated win still fits. Sol supplied the conditional swap. Iteration proves the claim. F630 currently breaks ties toward smaller sizes, so a worst-case implementation should deliberately choose a maximizing size at or above the threshold.

## Removing prior knowledge

With three or more stars the clean comparison table is determined. Two different cuts disagree on all edges between a nonempty interval and its complement. In the union of two matchings, the degree at any vertex is at most two. Thus every anchor would have to see at most two vertices of the opposite part. Since n≥6 all anchors must lie on the larger side. But each vertex on the smaller side sees at least three conflicting edges, impossible. This argument works bit by bit for any fixed number of clean single-cut labels with nonzero mask errors on the matching.

The first size f+(k−2f) is at least three unless f=1,k=3. In that exception two initial stars suffice for the decision even if they leave the cut ambiguous. The observed disagreements between two baseline cuts lie in the union of just two erroneous edges. Thus the smaller side must be a single nonanchor v. Both competing histories have a crossing error touching v, using different anchors. Buy v as the last star in either case. When the clean cut is identified, all visible errors are known and the usual policy applies.

For the [minimax upper bound](https://cs.uwaterloo.ca/~eblais/assets/pdf/minimax.pdf), average over a uniform matching at a fixed known cut. For achievability, buy a sufficiently large optimal first set in uniformly random priority order, then continue against identified errors using that same ordering for fresh choices. Every fixed matching has identical distribution after this permutation. The cut is recovered in the actual history order and never permuted in the observations. In the exceptional ambiguous case the decision gives the same coverage. Thus the average guarantee holds pointwise. The planner knows the count f, and F619 still performs the final independent audit.

## Evidence

Python3.13.12 -B -P offline.py, 1195532 inclusive units. Exact first-size monotonicity through ten pairs, zero to three spare probes, d=1,2,12 unpurchased positions and up to four batches. Shorter optimal ties occur, including empty openings when extra rounds are available. Tested every cut, matching and choice of three anchors at n=9,f=2 with no ambiguity. For two anchors at n=6,f=1 all 80 cross-cut repeat observations relative to first stored representatives agreed on the required extra vertex. Inference unknown. Next make baseline inference constructive without enumerating label tuples.
