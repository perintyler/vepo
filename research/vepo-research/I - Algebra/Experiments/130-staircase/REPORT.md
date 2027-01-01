# Factoring a high-order set of winning schedules

Let W minimize a known integer cost of degree d≥2 over a product of
finite domains. Lower-degree cases can use d=2. A job can take label
zero or any of its other labels. Use one indicator per nonzero label,
with at most one per job in a monomial. An additive cost on groups of
at most d jobs has such an expansion by taking differences from zero.
Include hard constraints as sufficiently expensive penalties.

**Claim.** Knowing the linear span of the evaluations of all monomials
through degree d−1 on W suffices, along with the cost, to recover the
finest partition of W into a Cartesian product of team projections.
If the rank of those evaluations is r, at most 2r+2 optimizations over
W with tie scores of degree at most d−1 suffice. For fixed d and explicit
domains the rest is polynomial. Optimizer calls may themselves be hard.

Run python3.13 -B -m unittest test_staircase here. Call polynomial(sizes,
factors) on pairs of sorted job tuples and integer-valued functions of
local label tuples. Then call staircase(sizes, polynomial_dict, choose).
The exact callback choose(score) must maximize score on W. It can use
evaluate(score, x). A term is a tuple of (job, nonzero label) pairs
in increasing job order. The constant term has empty tuple key. All
claims depend on the oracle contract.

## Construction

Order canonical monomials first by degree, then lexicographically by
their sorted lists of indicators. For equal degree, multiplying two
ordered terms by a common disjoint monomial preserves the comparison.
If a substitution repeats an indicator, collapse it. Distinct indicators
of a single job multiply to zero.

Scan evaluation columns in this order, retaining an independent basis.
Call retained terms standard. A nonstandard column is a unique combination
of earlier standard ones. Multiplying its equation by any disjoint
monomial expresses the product in earlier terms, provided it is still
within the degree bound. Overlap on the right only lowers the degree
or gives zero. Thus standard terms are closed under taking divisors.
For each divisibility-minimal nonstandard column store the equation with
its expansion in standard columns. Join every job occurring anywhere in
that equation. This uses the evaluation idea of the Buchberger–Möller
algorithm, see [Abbott et al.](https://doi.org/10.1006/jsco.2000.0411).

Reduce the cost, including degree-d terms with a reducible proper factor,
using these equations. Always process the largest term left, combining
coefficients and deleting zeros. Substitution strictly lowers the order
and works over rational coefficients. No rule of degree d is required.
Join all jobs within each remaining nonconstant term. Return connected
components.

Obtain the evaluation row space with the integer normal construction of
TEAMS.md. Here use the linear span including the constant column. Score
the monomial vector by a radix-packed basis of normals to the current
rows. An evaluation has zero score iff it is in their span. Query both
signs as needed until neither can enlarge the space. Row reduction
gives the pivot columns and directly expresses each nonpivot column
in them. The number of columns through degree d is polynomial for
fixed d, with rational sizes bounded by determinants. At most that
many ordered elimination steps are needed, with polynomial bit lengths
since one common denominator for the rules raised to the number of
steps suffices and coefficient growth per step has polynomial log.

## Why no team can be split further

Consider any true product factorization. Up to the chosen degree limit,
the global standard columns are exactly products of standard columns
on its factors. They are independent by the tensor product of evaluation
spaces on a Cartesian product. Any other monomial reduces through an
earlier local dependency into earlier products. Consequently a minimal
dependent monomial is internal to one factor and so is its unique normal
form. No equation merges distinct factors.

Every surviving mixed cost term has standard factors, since each of its
local factors has degree at most d−1. Extend the local standard sets to
bases of functions on the local winner projections. They already contain
the constant. The mixed terms are distinct tensor basis elements.
Unreduced degree-d terms inside one factor have no mixed coordinates.
The cost is constant on W, so every mixed coefficient must be zero.
No final edge crosses a true factorization either.

Conversely take the product of the projections of W to the returned
components. On that whole product every reduction equation holds,
since the jobs in it came from one component of a winner. Therefore
the original cost on this product equals the separated reduced cost.
Every projected choice minimizes its component contribution, or one
could improve a winner by swapping in a better component. Every point
of the product is then optimal. This proves exactness and fineness.

## Experiments

On 600 seeded instances including 172 cubic and 66 quartic expansions,
direct search checked 13,832 profiles, 10,879 partitions and all
lower-degree rules on winners. Two hundred pairwise controls also agreed
with TEAMS.md. Tests include a fourth job whose apparent quartic
interaction vanishes on the even-parity relation of the other three.

On Git d6036f206787580a4b0f6d8548b43e1579589ecf restrict to the six
varying jobs from OPTIMA.md at each phase count. Use its certified
binary relations as hard constraints. Among the primary winners,
apply two separate secondary cost models.

* Review groups are all four consecutive triples of these six jobs in
  chronological order. Charge each triple its number of distinct phases.
* Directory groups collect all jobs touching each top-level directory,
  with root files together. Charge each group for phases added beyond
  those already occupied by fixed jobs. Drop constant contributions
  from the fixed jobs.

| Phases | Secondary cost | Degree | Best | Remaining winners | Rank | Columns | Calls |
|---|---|---:|---:|---:|---:|---:|---:|
| 3 | None | 2 | 0 | 8 | 4 | 7 | 7 |
| 3 | Review | 3 | 4 | 1 | 1 | 22 | 3 |
| 3 | Directory | 2 | 0 | 8 | 4 | 7 | 7 |
| 4 | None | 2 | 0 | 216 | 11 | 11 | 12 |
| 4 | Review | 3 | 4 | 1 | 1 | 52 | 3 |
| 4 | Directory | 2 | 0 | 24 | 6 | 11 | 9 |

The directory controls had zero and three remaining charge groups.
Both retained the original partition among the six jobs. The review
model forced one schedule in each case, making all choices fixed.
These costs are hypothetical and the validation oracle scanned the
small explicit winner set. Every case was checked against all 203
partitions of the six jobs. Primary atomic semantics are unchanged.

## Record

Sat Dec 19 18:56:50 UTC 2026 Slot 19 clean Vepo CLI and MCP 2bb27f6. e2177909b10bdfaca5009ba2e6390d141c1f09b5fe9bfdb7afb74b56906bac69
to 03e96b60aa151a3aeac9d35a25a08af7c4519b6d64817def6746ec91a8404c38 op 3327. From the Slot set PYTHONPATH to absolute paths of
research/delta-algebra and this experiment in order. Run python3.13
-B -P on oracle.py and panel.py. Saved replays matched. The preliminary
test-before.py guessed parity rank seven. The four parity profiles are
independent on the linear columns including the constant, and their
products with the independent fourth bit double the rank to eight.
Corrected the expectation after test-pilot.txt. Sol staircase_review
confirmed the tensor argument, cost unknown.

Guarded batch, sync, op log and immutable reads audited bytes and modes
of 313 retained paths plus 3 additions. CHECK_CHANGED_FILES scoped vepo
check ran fmt only with lockfile advisory. 324 direct tests passed.
No Rust behavioral tests in this gate. Next hide the energy and test
how much more observation is necessary.

Evidence manifest SHA-256 9a6ea1d13079ad02e2f18af880a576ebaeb8b4c1382853cdc5f50c22a5bdb9fc.
