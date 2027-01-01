# How much scheduling freedom can we delegate at zero cost?

Give each job a nonempty, finite cost row indexed by phase 0 through h_i−1.
Prices are arbitrary integers. A rule (i,a,j,b) means x_i≥a implies x_j≥b.
Thresholds 0 and h_i are constants true and false. This allows holes,
deadlines, lag constraints, equality and cycles. Minimize total price.
Then give each job a nonempty menu. Each job chooses independently and
every joint choice must attain the minimum. Maximize the number of joint
choices, the product of the menu sizes.

**Two cuts suffice.** For explicit rows there are polynomial time and
bit bounds, including for returning implication descriptions of *all*
optima and *all* largest menu systems. The latter form a distributive
lattice in endpoint coordinates. Least and greatest refer to these
coordinates. A larger lower endpoint can shrink a menu.

Run python3.13 -B -m unittest test_lattice from this directory. Call
lattice.checkpoint(costs, rules). None denotes infeasibility. On success
optimal(labels) checks one schedule, maximum(menus) checks a proposed
largest product with sorted distinct entries. For two equal-price binary
jobs constrained by x≤y, either job can be free, and the other must be
fixed on the appropriate side. Both simultaneously free would admit (1,0).

## Whole-transaction semantics

Use GUARDS.md with exact before and after typed leaf states including
absence, and an immutable, globally prefix-incomparable set of touched
paths. Keep each job whole and preserve chronological order per path.
Constrain every consecutive pair on each path by x_i≤x_j, one implication
per threshold. Stable phase sort preserves each path projection. Adjacent
inversions exchange jobs on disjoint incomparable paths. Checks of
prefix blockers are preserved too, since no exchanged write can change
one. Thus every permitted schedule denotes the same partial tree function
on arbitrary legal starting trees. Any continuation seeing only atomic
success with the final tree or undifferentiated failure is invariant.
The orders form a sufficient trace class. A recurring leaf could admit
additional equivalent orders. Commits here denote typed first-parent
diffs. Ancestry, intermediate states, author intent, side effects and
repair diagnostics are outside this observer.

A temporary present version created by i and next changed by j spends
x_j−x_i intermediate checkpoint boundaries resident. This adds a pair
of unary prices. Count logical path incarnations, including repeated
object identities, excluding final survivors. This is one possible cost.
No phase capacity or requirement to use every phase is assumed.

## First cut and exact projections

Encode x_i by its nonconstant thresholds, high implies low. Put gain
c_i(k−1)−c_i(k) on threshold k. The gains telescope. A positive gain w
is a source arc of capacity w and a negative gain −w an arc to sink of
capacity w. Each implication costs more to violate than all finite
capacities combined. If the minimum cut violates one, no solution exists.
For a maximum flow, a cut is minimum iff no positive residual arc leaves
its source side, by the flow balance identity. The residual arcs are
therefore exactly a system of implications describing the optima. See
[Picard and Queyranne on all minimum cuts](https://doi.org/10.1007/BFb0120902).

Let D_i list exactly the phases occurring in some optimum. Phase p pins
threshold p true and p+1 false. Close the source and p under residual
reachability. They must reach neither the sink nor p+1. This is also
sufficient by taking that closure as the entire source side. Checking
only direct same-job arcs misses a path through another job, e.g.
A≥1 implies B≥1 implies A≥2. This removes phase 1 from A.

Absorb constants. Same-job rules hold separately on D_i. For all other
rules every combination obeys the rule iff the highest offered phase
of i meeting threshold a implies the lowest offered phase of j meets b,
i.e. max M_i ≥ a implies min M_j ≥ b. This uses independence of distinct
jobs. Filling any skipped interior values from D_i now preserves validity
and strictly increases volume. Every largest menu is an interval in D_i,
which can itself have gaps.

## Second cut and exact arithmetic

Index each interval by 0≤L_i≤R_i<|D_i|. Give each endpoint its own
thresholds and require L_i≤R_i. Convert cross rules by binary search
for the first catalog index meeting each threshold, on R_i then L_j.
Singleton optima witness feasibility.

We maximize a sum of scores s(R−L+1). We need integer scores preserving
all product comparisons including ties, with discrete concavity.
Let S be total catalog size, M the product of catalog sizes,
Q = 64(1+S)^3 M, T the bit length of Q. For k≥1 approximate Q log((k+1)/k)
by the first T terms of

    2Q sum over j≥0 of 1 / ((2j+1)(2k+1)^(2j+1)).

This is the atanh series. Multiply terms by T, floor separately, sum and
divide by T rounding down. The tail is below one by geometric comparison
with ratio 1/9. Total error is below three. Set s(1)=0. For each prime p
use the sum of approximations through k=p−1. For composites add scores
of prime factors with multiplicity. Trial division is polynomial here
because row lengths are explicit. All integer intermediates have
polynomial bit length.

Unique factorization gives exact ties. Error per s(k) is at most 3(k−1)
by (a−1)+(b−1)≤ab−1. Total error is at most 3S. Different possible
products have log separation at least 1/M, so ordering is strict.
Discrete concavity follows since 2 log k − log(k−1) − log(k+1) ≥ 1/k²
for k≥2, and Q/k² exceeds the possible error 12S.

For a nonsingleton catalog extend g(d)=s(d+1) to negative d by d s(2).
Expand g(R−L) by telescoping on the threshold grid. A lower threshold
has gain −s(2), an upper threshold r has gain s(r+1)−s(r).
The mixed coefficient for lower p and upper r, d=r−p, is

    w = 2g(d) − g(d−1) − g(d+1) ≥ 0.

It vanishes for d≤0. For Boolean thresholds u,v, implement wuv by
gain w on u and an arc from u to v charging wu(1−v). This uses at most
quadratic many arcs per job. Compare the ordered-label construction of
[Ishikawa](https://doi.org/10.1109/TPAMI.2003.1233908).
The second residual network encodes all largest products. Closed sets
are closed under union and intersection, hence endpoint max and min.
Source reachability and the complement of reverse sink reachability
give the extremes. Both cuts use shortest augmenting paths, polynomial
independently of capacity magnitudes.

## Bounded evidence

In 1,600 seeded small instances, 547 were infeasible. Across feasible
cases enumeration checked 19,840 label vectors and 691,403 products,
including 28 cases with multiple largest menus. A separate arithmetic
check covered 100,000 tuples with 546 distinct products.

On Git d6036f206787580a4b0f6d8548b43e1579589ecf the 249 first-parent
jobs have 1,756 edits on 432 paths, 774 distinct precedence pairs and
1,324 temporary present versions. For four phases, milestone cost is
absolute displacement from floor(4i/249), summed over zero-based jobs.
That reference schedule has residence 215.

| Cost | Minimum | Largest volume | Jobs with choices in least system |
|---|---:|---:|---:|
| Zero | 0 | 32,614,907,904 | 28 |
| Residence | 0 | 256 | 4 |
| Milestone | 0 | 1 | 0 |
| Sum | 189 | 36 | 4 |

All 249 jobs individually support all four phases at minimum residence.
Only four can have choices in the least largest system. Thus marginal
freedom can be very misleading. For each row, six samples (possibly
repeated) checked exact typed replay to the 425-leaf tip and equality
of normalized guarded plans. Sixteen samples changed order. The product
counts distinguish phase vectors even when execution orders coincide.
These are logical freedoms and costs. No measured labor or runtime
saving follows. Next charge once per distinct checkpoint touching a
path, where linear residence no longer gives the right objective.

## Reproduction and controls

Sat Dec 19 18:28:46 UTC 2026 Algebra 124 from f01e66dd09cf64219a17f940f0497b12896a1c1e438fd917b808aa7e50fab2b2 to 84a07e4170973ee70bd25d9bc2dc07c0a3cd38ec26819cb70f56c499266e633e op 3316 on vfr-1219-algebra.
In Slot 19 Git as above, Python 3.13, set PYTHONPATH to the saved
research/delta-algebra directory and the experiment directory in that
order. Run python3.13 -B -P on oracle.py, transitive.py and panel.py in
this experiment from the Slot. Saved replay byte matches all three.
The first pilot missed indirect phase exclusion in reported domains.
See pre-indirect.py and indirect.txt, then transitive.txt. Sol
lattice_menus independently checked the reduction and extremal argument,
cost unknown. Prime-additive tie treatment by lead.

Clean Vepo CLI and MCP 2bb27f6. Slot sync, op log and immutable reads
confirmed 290 retained files unchanged and three added bytes and modes.
CHECK_CHANGED_FILES on these three with vepo check ran fmt only, host
lockfile warning. Direct selection in direct.txt passed 301 tests.
No Rust behavioral tests in this gate. No infrastructure change.

Evidence manifest SHA-256 82ed55fb9c603c166588090a7fb6e8bf6168eb52fc7a3d0096f94c2fab50c8c2.
