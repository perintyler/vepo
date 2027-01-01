# What batching costs can a flow optimizer handle?

Give jobs a common explicit chain of h phases and arbitrary signed integer
unary prices. Each ordered pair i→j requires x_i≤x_j and charges an integer
g(x_j−x_i). Use the trace observer of LATTICE.md. For each path take its
consecutive touches, including across absence. With independent logical
paths, compiling one exact atomic guard plan per phase requires precisely

    number of touched paths + sum over pairs of 1[x_i < x_j]

guard roots across the plans. The first touch of a path opens a root.
Each strict change of phase opens another one, even across a deletion.
This counts checks on typed leaves or their absence in the guard model,
including guards of canceled writes. It does not count distinct blobs or
system calls. Stable phase order preserves the whole partial tree function.

**Dichotomy.** If the first differences of each price are nondecreasing,
one can compute all minimum schedules and all maximum independent menu
systems in polynomial time as implication descriptions. Conversely for
any fixed h and fixed price g with a decreasing pair of consecutive
differences, even finding the minimum with that price alone on the edges
is NP-hard given arbitrary unary prices. A three-layer DAG suffices.
For the split charge alone, three pinned jobs suffice without any unary
price, while two distinct pinned phases admit polynomial scalar optimization
when other windows are unrestricted.

## Convex side

Run python3.13 -B -m unittest test_curvature here. curvature.convex takes
cost rows, triples (i,j,g) and optional threshold implications. It returns
the Lattice interface from lattice.py. Add the phase order implication at
every threshold. Extend g to negative gaps by its first slope (h=1 needs
no extension). Expand the reward −g(y−x) in thresholds. The gain for x≥k
is g(1)−g(0), for y≥r it is g(r−1)−g(r). The mixed weight is

    g(d−1)+g(d+1)−2g(d) for d=r−k.

This is zero for d≤0 and nonnegative everywhere. Summing differences
telescopes to the reward up to a constant. Add gain w at the first
threshold and an arc of capacity w to the second for each mixed weight.
The residual graph characterizes all minima by closure. Reuse the exact
menu optimizer on these implications with zero prices (the redundant
zero-price cut has no augmentations on feasible input). Evaluate actual
prices on one optimizer to recover constants. There are O(h²) arcs per
pair. This specializes ordered-label cuts as in
[Ishikawa](https://doi.org/10.1109/TPAMI.2003.1233908) and binary regularity
as in [Kolmogorov and Zabih](https://www.robots.ox.ac.uk/~cvrg/trinity2005/kolmogorov_zabih_pami04.pdf).
The general conservative valued constraint dichotomy of
[Kolmogorov and Živný](https://arxiv.org/abs/1110.2809) gives context.
Here the hardness proof keeps an acyclic order, realizes actual guards
and, in the split case, eliminates the arbitrary unary prices.

## Negative curvature creates a cut reward

Suppose 2g(d)>g(d−1)+g(d+1), 1≤d≤h−2. From an undirected MaxCut
instance create X≤Z≤Y per vertex with respective allowed sets {0,1},
{0,d+1}, {d,d+1}. Their low/high bits are nondecreasing. Charge M times
the high bit of Y minus M times the high bit of X. Choose M greater than
the edge count in the construction times the range of g. A constant
assignment of all bits witnesses that paying M cannot be optimal.
Enforce domains by an additional unary penalty exceeding that edge
variation plus twice nM for n vertices, defining the bits arbitrarily
as 0 or 1 outside the sets. This uses finite polynomial-size integers.
Each vertex has one common bit and chain cost g(0)+g(d). For each
undirected edge uv introduce X_u→Y_v and X_v→Y_u. Both orders are
automatic. Equal bits pay 2g(d), unequal bits g(d−1)+g(d+1). Thus the
optimum recovers the maximum cut. Every pair can be implemented by a
fresh path created at the tail and deleted at the head, so each job is
one whole exact transaction and each path has just two edits.

## Three pins, no unary costs

For g(d)=1[d>0] at h=3, pin P0,P1,P2 to 0,1,2. For each vertex add

* X→Z→Y and X→P1→Y,
* W=3+degree(v) parallel copies of P0→Z→P2.

Keep the cross arcs above. The layers are {P0,X}, {P1,Z}, {P2,Y}.
Each copy uses a separate path. The extreme pins cost W if Z is extreme,
2W otherwise. A middle Z can be changed to 0 with X=0,Y=1, saving W
and incurring at most two local splits and degree(v) new outgoing cross
splits. Incoming costs cannot rise. Thus Z is extreme. For Z=0, X=0
is forced and Y=1 strictly improves over 2 by the middle pin, without
raising cross costs. Symmetrically Z=2 forces Y=2 and favors X=1.
The noncross price is W+2 in either case. With m undirected edges,

    minimum splits = sum_v (W_v+2) + 2m − MaxCut.

Function pinned_split constructs the ordered pairs and offset. For a
simple DAG one may replace each parallel arc by a distinct two-edge
path. Optimizing the new intermediate job costs exactly one when the
endpoints differ, zero otherwise. This may increase height. On longer
chains with these same three pins, retract monotonically onto the pinned
phases. More generally retraction onto any nonempty pinned phase set
preserves order and can only remove splits. Thus with at most two
distinct pin labels and full windows elsewhere, a two-label cut suffices
for the minimum. Check pin feasibility. Without pins use one phase.
Retraction can lose other optimal schedules and their menus.

## Controls and execution

Exhaustive labels for all 75 simple labeled graphs with 1 to 4 vertices
checked 266,376 feasible assignments in the three-pin construction.
In 1,400 seeded convex instances, 224 were infeasible. The feasible cases
checked 22,762 phase vectors and 621,066 products with 128 ties between
largest products. These checks include cycles, repeated pairs and signed
prices.

On the 249 first-parent jobs of Git d6036f206787580a4b0f6d8548b43e1579589ecf,
charge absolute displacement D from floor(hi/249) at job i plus each
gap price, with 432 paths and 1,324 consecutive pairs. The reference uses
those chronological phases. Rows use the lowest phases of the least
largest system. The chord uses d/(h−1), a lower bound for a split.

| h | Schedule | D | Guard roots | Index writes | D + splits |
|---|---|---:|---:|---:|---:|
| 3 | Reference | 0 | 566 | 559 | 134 |
| 3 | Linear | 81 | 486 | 479 | 135 |
| 3 | Quadratic | 81 | 486 | 479 | 135 |
| 3 | Chord | 1 | 568 | 561 | 137 |
| 4 | Reference | 0 | 631 | 631 | 199 |
| 4 | Linear | 61 | 551 | 551 | 180 |
| 4 | Quadratic | 122 | 501 | 494 | 191 |
| 4 | Chord | 0 | 631 | 631 | 199 |

At four phases the quadratic solution removes 130 guard roots and 137
writes. Shape checks stay at 1,612. The number of parts counted by fold
during composition rises from 33,839 to 34,471. At three phases both
unscaled surrogates lose even to reference under the split objective.
The chord lower bounds for D + splits are 70 and 215/3. In all 14 tested
executions (including opposite extremes, potentially repeated), one plan
per phase executed on the typed index and their composition matched the
original normalized plan. This measures logical operations. Timings,
optimality for the split charge on Git, and general merge behavior remain
open.

## Record

Sat Dec 19 18:33:22 UTC 2026 84a07e4170973ee70bd25d9bc2dc07c0a3cd38ec26819cb70f56c499266e633e to 3d7a1ecd780ad589e81b328e6531e07569fff1876f3c61500606de431d4ecd33 op 3318. Vepo CLI and MCP clean
2bb27f6. From the saved Slot 19 set PYTHONPATH to the absolute paths of
research/delta-algebra and this experiment, in that order. Run python3.13
-B -P on oracle.py, hard.py and panel.py in this experiment. Saved replay
matched byte for byte. In panel output after name are optimized objective
(chord scaled by h−1), menu volume, displacement, gap counts, displacement
plus splits, guard roots, writes, shape checks, value checks, compositions
and parts. Independent Sol gapproof confirmed the general proof, gave
another three-pin construction and contributed two-pin retraction. Lead
simplified to three layers with multiplicities. Costs unknown.

Guarded batch and sync confirmed by op log, bytes and modes of 293
retained and 3 added files. Scoped vepo check with CHECK_CHANGED_FILES
ran fmt only, host lockfile advisory. Direct suite 305 passed. No Rust
behavioral tests this gate. Next test exact split pricing by dependency
ideals separating two binary subproblems.

Evidence manifest SHA-256 de59a088f79cc8fd4bacac5f1f1cc5aeeb181f4a2a904f95ac963d9d86acf9e3.
