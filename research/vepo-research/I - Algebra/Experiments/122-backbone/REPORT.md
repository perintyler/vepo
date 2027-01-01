# Compile the choices that survive optimization

Call freedom(batch, phases) on a WAVES.md batch. It computes the same
optimum and maximum autonomous volume as ELIMINATE.md, with exact
assignment and maximum-product counts. choices lists every phase each
job could take in some optimum. allowed lists one largest product of
phases for which every combination is optimal. Both follow batch.order.
bags contains the exact number of global optimal completions for every
supported local assignment in each elimination bag.

## Two passes and one sparse optimization

Solve the ordinary single-phase-label problem by elimination. For each
step, a bag contains the removed job and its remaining neighbors.
Its table gives the best loss and number of ways inside the region
for each assignment to those neighbors. Subtract that minimum from
the sum of local loss and child minima at each bag assignment. All
these regrets are nonnegative. Summing over bags cancels the interior
tables and leaves global loss minus optimum. So the joint optimum
relation is the join of the local zero-regret relations.

Propagate feasible boundary assignments in reverse elimination order,
carrying the number of optimal completions **outside** that region.
At each root the value is the product of other component counts.
For each reached boundary, keep exactly the zero-regret labels.
Multiply the outside count by all child counts to get the exact bag
multiplicity. For each child divide that product by its own count
and add to the outside count at the corresponding child boundary.
This sums disjoint choices on the eliminated side. Induction shows
that all and only extendable bag assignments survive and every bag's
counts sum to the global count. Their supports still join exactly to
the optimum relation. This uses the same acyclic structure as
[Yannakakis's join algorithms](https://www.vldb.org/dblp/db/conf/vldb/Yannakakis81.html).

A Cartesian product of nonempty menus is safe iff its restriction to
each bag is a subset of that bag's support. For each bag start with
its supported tuples as singleton menus. Process one axis at a time,
grouping by all other menus and replacing the available single labels
by every nonempty subset. This generates each supported local product
once. At each step an assignment is admitted iff all choices at the
new axis are admitted at the preceding step. Counts cannot decrease.
For each such local product maximize volume inside the region given
its boundary menus. Multiply child maxima and the eliminated menu
size. A missing child entry rejects that candidate. Sum multiplicities
at ties. This is exactly the final optimization from ELIMINATE.md
restricted to supported rows.

The two limits independently cap ordinary assignment candidates and
total supported local products. The second pass inspects at most
the ordinary candidates. Product generation costs polynomial work
per resulting product, including grouping, bitsets and boundary
lookups. The worst case remains exponential even if nothing is
forced. These are structural counts, not timing estimates.

## Sharp arity, and why counts matter

An elimination order of width w suffices for reconstructing the whole
optimal relation from support projections on bags of size at most w+1.
This is sharp even for two phases. Let n=w+1 at least two. Use a clique
oriented forward, each weight two. Its advancing reward on binary labels
is the linear term with coefficients 2(i-1) for i starting at one,
minus twice the number of pairs of ones.

Add two private two-edge trees per coordinate. An anchor a to b of
unit weight with just one extra arc a to i or i to b always has the
unique best values a=0,b=1 for fixed core labels. Give the positive
extra arc weight c+1 and the negative one weight 2(i-1)+1. Thus up to
a constant the reward on the core becomes

    c t - t(t-1),    t the number of ones.

The graph is acyclic with all private sources first and sinks last.
Remove the private trees first to attain width w, necessary by the
clique. At c=1 the optima require exactly one 1. At c=0 at most one
is allowed. Their projections to every proper core subset agree.
The auxiliaries have fixed identical values, so even every projection
of size w on the full graph agrees. Two labeled disjoint copies
swapping c values preserve also the total number n(n+1) of optima.
These are constraints on the information supplied by support alone.

In contrast, normalized extension counts for the endpoints of each
factor determine the whole optimum support among objectives on these
scopes. Indeed if two uniform optimum distributions have the same
factor marginals, the expectation of the first objective under the
second equals its minimum. Every point of the second support must
therefore minimize the first. Reverse the argument for equality.
This is identifiability and gives no claim of efficient reconstruction
from marginals alone. The proof even works for arbitrary distributions
positive throughout their respective optimum sets. Sol projections
supplied this distinction and the sharp construction.

## Algebra 122 evidence

Sat Dec 19 18:14:32 UTC 2026 Git d6036f206787580a4b0f6d8548b43e1579589ecf.
CLI MCP 2bb27f6. Parent e684af4ab735af6981ebd6e14b9c3a6a0affe038554ea2589e5c4f217d495435 saved b4f402727c281ba495df052338993f7a1a253fa9e9a3af910f3e0266105442f2 op 3310.
MCP digests confirmed. Slot sync audited 287 paths with 284 retained.
Configured scoped Vepo check passed fmt only with host lock warning.
292 direct tests passed. Python 3.13.12. Run python3.13 -B -P on
oracle.py and panel.py with Slot research/delta-algebra on PYTHONPATH.
Exact saved replays matched. Fresh Sol projections supplied the sharp
counterexample and marginal argument. Cost unknown.

1176 direct cases, all directed acyclic systems in fixed order
through five jobs at two phases and four jobs at three. All bags and
extension counts matched complete enumeration and joined back exactly.
9972 local products and 28353 ordinary candidates vs 96450 lifted
candidates in 121, excluding the costs of propagation. 4096 weighted
four-job objectives yielded 40 optimal relations and no marginal
collision. Core obstruction compared 44 deletion projections.

Git panel closed two-phase menus in all 419 files. 337 of 902 jobs
can choose independently, 343 had multiple optimum labels individually.
Only four files require coordination to obtain all joint optima.
1616 local products after 35802 ordinary candidates. Three phases
402 independently free of 844 jobs, four phases 479 of 844, 418 files
each. Same optima as 121 where previously solved. Menus at 3 and 4
required 3152 and 6488 supported local products after ordinary passes.
One 58-job file exceeded dense budget, requiring 3186012 and 94958920
ordinary candidates. Next use exact dual screening to address that case.

Evidence manifest SHA-256 977dbdb1d840e913acc05d8c44a61b4789ecfdc23d11e394bed0390a7543f6ef.
