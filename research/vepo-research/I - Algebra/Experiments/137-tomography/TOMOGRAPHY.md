# Pricing a trace identifies all path-pair weights

Take jobs 0 through n−1 in chronological order. A feasible schedule
assigns phases 0,1,2 nondecreasing on consecutive touches of each
path. Its price is an integer constant, arbitrary additive integer
job charges, and w_ij for each strict phase increase between consecutive
touches at i<j. Here w_ij counts paths with this pair. Assume no other
order constraints or pins. In the prefix-incomparable guarded tree
model this charges exactly the total guard roots when the constant
equals the number of paths. See CURVATURE.md for the atomic observer.

A caller can request a quote F(a,b) on any chronological labeling:
phase 0 for i<a, 1 for a≤i<b and 2 for i≥b, with 0≤a≤b≤n. All such
requests are legal. This is a different interface from selecting one
winner using tie preferences. We give a research adapter, with no
claim that the installed CLI exposes this interface.

**Complete invariant.** The quotes determine every w_ij, the baseline
price at all ones and the unary differences from phase one. Conversely
these determine feasibility and price on every candidate schedule,
even nonchronological ones. This equivalence concerns the pricing
problem, independent of file identity and the effects of the jobs.
Equal prices do not imply equal resulting trees.

## Reconstruction

Let R(a,b) count weighted pairs i<a and j≥b. Splits at the two cuts
are the union of pairs crossing a and pairs crossing b. Subtracting
the intersection once gives

    R(a,b) = F(a,n) + F(0,b) − F(0,n) − F(a,b).

All unary costs cancel. For any two disjoint ordered intervals
[A,B), [C,D) the total weight from the first to the second is

    R(B,C) − R(A,C) − R(B,D) + R(A,D).

Thus four mixed quotes suffice, with the boundary terms canceling.
In particular take singleton intervals to identify every pair.
The weight crossing one cut at t is R(t,t). Subtract these single
cut charges from the boundary quotes and take neighboring differences.
Along F(a,n) moving a right changes one job from phase 1 to 0.
Along F(0,b) moving b left changes one from 1 to 2. This fixes all
unaries up to shifting each by a constant, absorbed in the baseline.
The implementation computes the cut differences directly from recovered
edges.

Two phases fail. With three jobs use one edge 0→2 or instead two edges
0→1 and 1→2, all unit weight. Both give single-cut prices 0,1,1,0.
At phases (0,1,2) the charges are one and two respectively. Single-cut
prices cannot recover even feasibility for nonchronological schedules.
The three-phase test works because the split charge saturates. Linear
residence prices are already additive on ordered endpoints.

## Sparse procedure and dense limit

Run python3.13 -B -m unittest test_tomography here. Call
tomography.reconstruct(n, price) with a deterministic quote function.
Surface.price returns None for an order violation. The implementation
presumes the model. Unqueried answers of an arbitrary oracle could
contradict it.

Recursively bisect the job list. Every pair belongs to the cross
rectangle at its first separating split. Measure each such rectangle.
Zero total certifies emptiness by nonnegativity. In each nonempty
rectangle, bisect the longer side, measure one child and subtract
to determine the other. Stop at singleton pairs. Cache all requests.
This is a restricted weighted graph search. Compare
[Choi's additive query algorithms](https://proceedings.mlr.press/v30/Choi13.html)
with arbitrary subsets. Our primitive queries only two chronological
boundaries with superposed unary charges.

For k positive pairs, this takes O(n + k log(1+n²/k)) quotes, with
linear cost for k=0 and n≥1. There are at most n−1 initial rectangles
and 2n+1 calibration quotes. Give a rectangle from job recursion depth
j and local bisection depth l the level t=2j+l. Its longest sides begin
at most 2^(ceiling(log2 n)−j−1), hence t≤2 ceiling(log2 n).
At any level there are at most sum_j 2^j 2^(t−2j) ≤ 2^(t+1) rectangles.
Rectangles at the same level are disjoint, so at most k can be nonempty.
Sum min(k,2^(t+1)) to bound the number of bisections. This counts
queries separately from the cost of each response.

For arbitrary integer prices and fixed known support of size k, at
least 1+2n+k scalar quotes are necessary in the worst case for exact
recovery. In normalized coordinates each answer is a linear form
with integer entries. Any shorter transcript has a nonzero integer
kernel vector on these coordinates. The finite set of possible query
subsets admits a uniform finite bound on one such vector per deficient
subset. Choose all positive prices larger than that bound before
running the learner. The perturbation preserves support and all answers
and therefore the adaptive transcript. The normalized models differ.
In the dense case this lower bound is exactly the number of chronological
schedules. The upper bound also never exceeds that number.

## Evidence

All 761 weight patterns for up to four jobs with weights 0,1,2
and seeded signed job prices recovered exactly. The test checked
all 59,809 phase vectors, including illegal ones. At 256 jobs there
are 33,153 possible quotes. The empty, adjacent-chain, scattered
255-edge and dense controls used 1,262, 1,749, 4,152 and 33,153.

For Git d6036f206787580a4b0f6d8548b43e1579589ecf, each quote formed
the union of touched path masks independently per phase and added
absolute displacement from floor(3i/249). The caller saw only an
integer. Of 31,375 possible quotes, 4,796 sufficed to recover all
774 weighted consecutive pairs, all normalized unary charges and
the baseline 598. The inferred model yielded the known optimum
566 including 432 initial path roots. A three-phase execution
reproduced the 425-leaf final snapshot and the original normalized
plan, with 559 index writes.

The quote implementation performed 1,194,204 job visits. Directly
reading the 1,756 path edits is cheaper when available. This experiment
measures how much a restricted pricing interface reveals. It does not
recommend replacing an available path index by repeated replay.
