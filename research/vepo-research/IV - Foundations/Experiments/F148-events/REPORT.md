# Rare Boolean successes on a single circle

Use independent marks with arbitrary interior rates p_i and F147's scans to the next other mark or exhaustion. A_i is any event on the transcript from root i, A their intersection. Put h=P(A)>0, b_i=P(A_i), R=√(Π b_i) and Z=2 ln(h/R). Uniformly over the number of marks, rates and events,

    max(Z,0) = O(h^(1/13)) as h→0.

In contrast F147 allows logarithmically growing additive KL excess and F144 allows linear log excess after repetition across independent circles. A single circle can still have positive Z for arbitrarily rare events. The power here is a bound, with a gap to the example below.

## Two ways to recover the product bound

For any subset E of the intersection, tilt to Q=μ conditioned on E. If every word in E has at least two marks, the F147 correction G vanishes. If all words force a specified root i to be marked, the only possible singleton is i and its correction ln(p_i/1) is nonpositive. Thus in either case P(E)≤R, since each transcript divergence dominates −ln b_i. This remains true replacing the A_i by narrower transcript events containing E. Sol event_limit independently showed the forced case by cutting before that root.

In particular for any two distinct anchors i,j the part of A where they disagree has mass ≤R. Split by the two orientations and refine both anchor events by their prescribed root values in each part. Both parts satisfy a forced bound. Cauchy–Schwarz combines the two square roots into at most R. The equal part has mass ≤5 b_i b_j if all unmarked roots are accepted. Both absent costs at most b_i b_j. If p_i,p_j≥1/2, conditional on both marked the two anchor acceptances depend on disjoint open arcs. Their individual conditional probabilities are ≤b_i/(p_i p_j) and ≤b_j/(p_i p_j). Multiply and restore the conditioning probability. If either rate is smaller than 1/2 then its acceptance exceeds 1/2 and the crude bound by the other marginal suffices.

## Uniform decay

Assume h>R, hence no forced root and every unmarked root is accepted. Under Q=μ conditioned on A let e be the empty probability and s_i the singleton probabilities. Write z_i=1−p_i. Since Π z_i≤R²<h² and the empty word succeeds, e=Π z_i/h<h. Every positive s_i equals e p_i/z_i. Let δ=h^(1/13).

If all s_i<δ, then the total singleton mass is O(δ). At most four indices have z_i<√e since Σ ln(1/z_i)=ln(1/e)+ln(1/h)≤2ln(1/e). For the others sum s_i≤√e Σ p_i≤2√e ln(1/e)=O(δ). The part with at least two marks has probability at most R, so h−R=O(δh).

Else take i with s_i≥δ. Then z_i≤h/δ. If Q(X_i=0)<δ the forced bound already gives h−R≤δh. Otherwise t=P(A|X_i=0)≥δ². On these successful words at most one other trial reads i. Remove one other index j maximizing its conditional probability of reading i. Partition the rest into two groups each with total such conditional probability at most 2/3. Indeed each remaining weight is ≤1/2 and total ≤1. If total exceeds 2/3, take one weight in [1/3,1/2] or accumulate smaller ones until reaching 1/3. The complement then weighs ≤2/3. A single-root system is trivial.

In either group the simultaneous event that each trial accepts without reading i has probability at least t/3 conditional on X_i=0. This event is independent of X_i as the path avoiding i uses only other coordinates. Apply F146 to these transcript events, assigning the sure event elsewhere. The product of marginal acceptances in each group is ≥(t/3)^3. Thus

    b_i b_j ≤ h² (3/t)^6 ≤ 729 h²/δ^12 = 729 hδ.

The two-anchor estimate finishes h−R=O(hδ), hence the stated logarithmic bound.

## Persistence and checks

Take three independent marks with odds m,m,1/m and accept an unmarked root or exhaustion. Then h=(2m²+m+1)/(m+1)³. Substitution gives

    exp Z − 1 = m³(m²+m+1) / ((2m²+2m+1)² (m(m+1)²+1)).

This is positive with Z∼h²/16. The first grid of unequal odds failed to show this effect. It appears on tuning the third odds below one. Run python3.13 -B check.py and python3.13 -B small.py, deterministic structural charge 369640. The first uses integer comparisons over every unmarked-accepting mask at eight triples and the second exact ratios for m=1 through 10^6 at powers of ten. Costs unknown.

[Yu's strong Brascamp–Lieb inequalities](https://arxiv.org/abs/2102.06935) study nonlinear, dimension-independent and small-set estimates. The result here exploits the scan geometry of one Boolean execution, an assumption lost on taking independent copies. Next turn strategy covers and the cyclic bounds into replayable software certificates.

Saved 43bdf413c975c74ad9d6160768ba48ca28e9fca96d3e14e955688998abf05482, base d6036f206787580a4b0f6d8548b43e1579589ecf. No Slot edits. EVIDENCE.sha256 digest 4db0e97080c2c1e848586ff0e2e727c7c0deb41255387d2cee0f4a6d89e48518.
