# The finest teams that can work independently at no loss

Let every job choose from a finite nonempty domain. Minimize any sum of
unary and pairwise integer costs over the product. Encode a hard pair
constraint by adding more than the entire finite cost range on violation,
assuming a feasible assignment exists. Let W be the set of all minimizers.
A team chooses any assignment in the projection of W to its jobs.
A partition is autonomous if every combination of team choices is in W.
The goal here is to keep **every** winning choice.

**Theorem.** An affine basis of the winners in one-hot coordinates and
the pair cost tables determine the unique finest autonomous partition.
Every other autonomous partition is a coarsening. If the affine dimension
is r, at most 2r+3 calls to an exact optimizer with unary tie breaking
suffice. The remaining computation and bit lengths are polynomial for
explicit domains and tables. No enumeration of the optimum relation is
necessary. This is an oracle result. Optimization itself can be NP-hard.

Use teams.factor(domain_sizes, pairs, choose). Supply every pair as
(i,j,table) with i<j. The callback choose(scores) must return a winner
maximizing the sum of supplied scores, one per chosen job value.
This is a contract with the caller. Domain checks cannot detect an
inexact optimizer. Run python3.13 -B -m unittest test_teams here.

## Geometry and price

Write V for the rational span of differences of winners. Represent each
assignment by one 1 per job and zeros elsewhere. Take a reduced row
echelon basis of V. Join jobs touched by each basis row and take connected
components. This is the finest partition preserving V under projection
onto each block (setting all other coordinates to zero).

Indeed, projecting any row to the block containing its pivot preserves
all pivot entries. In V those entries uniquely determine the row.
Conversely, if all row supports lie inside blocks, projected rows are
in V. Every autonomous partition preserves V, since swapping one block
between winners realizes the projected difference as a winner difference.

On the affine hull, expand the cost around one winner. For each pair
of basis rows u,v in distinct current blocks, sum the mixed contribution
over **all** pair tables T:

    B(u,v) = sum over i<j of u_iᵀ T_ij v_j + v_iᵀ T_ij u_j.

Merge the two blocks precisely when some such coefficient is nonzero,
then take transitive closure. A true autonomous partition has zero mixed
coefficients across teams. Four winners obtained by independently
varying two team projections have zero alternating cost difference.
Bilinearity extends this identity to their spans, including the basis
rows. Thus each merge is necessary.

Conversely the final blocks preserve V and all cross terms vanish there.
Recombining winner projections stays in the affine hull and is a valid
one-hot assignment. Cost on this hull separates by block. No block
contribution can differ across winners, since replacing the more
expensive one by the cheaper would beat the minimum. All recombinations
therefore win. Together these arguments prove the theorem.

Neither test alone suffices. Two binary jobs with x≤y at zero price have
full affine dimension two in their binary coordinates but cannot separate.
Conversely, the energy 2[x≠y]+xz−yz ties x to y and leaves z entirely
free. A dependency graph on raw tables would merge all three jobs.

## Obtaining a basis

Get one winner at zero scores. From the current row basis, for each
nonpivot coordinate form a normal giving that coordinate minus its
reconstruction from the pivots. Clear denominators. Every normal's
value on a difference of assignments has absolute value bounded by its
1-norm. Combine all normals as digits of one score vector in radix one
plus twice the largest such norm. A zero score difference is equivalent
to vanishing of every digit, by reduction modulo the radix and induction.

Maximize this score and if needed its negative. Either a new independent
winner is found or both extremes agree with the origin, certifying the
whole affine span. There are r successful extensions and one terminal
round. Scores are integral. For ordinary cost minimization multiply the
original cost by one plus the sum of the per-job score ranges and subtract
the scores. This implements the tie breaker. RREF entries are ratios of
minors of a matrix with entries in {−1,0,1}, hence have polynomial bit
length. Clearing denominators and radix packing still take polynomial
bits. Scores can exceed machine integer widths.

Compare the explicit relation factorization of
[Olteanu et al.](https://doi.org/10.1016/j.tcs.2008.05.004) and the
affine hull oracle methods in
[Walter, Investigating Polyhedra by Oracles](https://research.utwente.nl/files/194270701/Dissertation_M_Walter.pdf).
The contribution here is using the restricted quadratic form and the
affine span to factor an implicitly specified minimizer relation.
The proof assumes pairwise costs, including all feasibility penalties.
Higher-order constraints can invalidate the conclusion.

## Evidence

On 2,100 seeded small instances, direct cardinalities of projected winner
sets verified all 96,790 partition decisions. The mixed step changed the
affine answer in 206 instances. A connected chain of 36 tied binary pairs
with canceling interactions has 68,719,476,736 winners. The oracle chooses
each tied bit by its combined score. The algorithm recovered all pairs
in 39 calls. In the three-pin construction on the complete graph of 40
vertices, the oracle picks the 20 largest changes in triple score.
The 137,846,528,820 winners factor into three fixed pins and a single
120-job team. The algorithm used 43 calls. Both large examples have
specialized exact optimizers.

On Git d6036f206787580a4b0f6d8548b43e1579589ecf use the OPTIMA.md
receipts to implement the tie oracle over the surviving relations.
With 249 jobs, only six vary at each phase count. Check all 203 partitions
of those six by direct enumeration separately for each case.

| Phases | Rank | Calls | Largest score bits | Autonomous active teams | Choices per team | Winners |
|---|---:|---:|---:|---:|---|---:|
| 3 | 3 | 6 | 1,730 | 3 | 2, 2, 2 | 8 |
| 4 | 10 | 14 | 2,774 | 5 | 3, 4, 3, 3, 2 | 216 |

At three phases group jobs 160, 162, 164 and 165 together. At four
phases only jobs 80 and 81 need grouping. All others may stand alone.
The four-phase result keeps all 216 choices where separate per-job
menus had maximum volume 162. This is an option count under the given
atomic observer, without claims about human throughput. The Git oracle
already has a small explicit representation from OPTIMA.md. Its purpose
here is validation against a real history.

## Record

Sat Dec 19 18:52:30 UTC 2026 Slot 19, CLI and MCP 2bb27f6 clean. From 55c7bd8b67687736439b5a403c075c59046e0b1f3a5141f54a48cab6745e6f97
to e2177909b10bdfaca5009ba2e6390d141c1f09b5fe9bfdb7afb74b56906bac69 op 3324. From saved Slot set PYTHONPATH to absolute paths
of research/delta-algebra and this experiment in order. Run python3.13
-B -P on oracle.py, large.py and panel.py in this experiment. All three
saved replays matched. A first invalid-input fixture failed in the mock
oracle itself. Replaced by a mock returning the invalid label directly,
see bad-fixture.py and bad-fixture.txt. Fresh Sol teams_review confirmed
proof and contributed the compressed normal query. Cost unknown.

Guarded edit, sync, op log and immutable reads compared bytes and modes
of 310 retained paths and 3 new ones. CHECK_CHANGED_FILES scoped vepo
check ran fmt only, host lockfile warning. Direct tests passed 320.
No Rust behavioral tests. Next attempt degree-d generalization via
standard monomials on the optimum relation.

Evidence manifest SHA-256 ca6d8be2c4be086db15b9d1e1e2d1c9672236bd179d4ab63cc445d3b402c2cdd.
