# Recover every optimum from a local price proof

Run from the Slot root with the pinned Git objects available.

    python3.13 -B research/delta-algebra/verify_optima.py

The program checks the receipts, extracts every optimal phase vector,
and tests all distinct execution orders for typed replay and equality
of normalized guarded plans. Use PRICES.md and SPLITGUARD.md for the
atomic observer and score. This concerns stable phase sorts preserving
every path projection, with globally prefix-incomparable touched names.
Ordinary Git merges and observation of intermediate states are outside
the claim.

## Exactness despite inexact prices

Suppose a certificate yields

    Q C(x) = L + sum of m nonnegative local regrets

for every feasible x. Costs C are integral, Q positive, and a feasible
witness has total regret s<Q. Thus all optima have regret s and every
other feasible assignment has at least s+Q. Keep the hard constraints
and discard every local choice whose regret exceeds s. No optimum is
lost. In particular if (m−1)s<Q this already defines the exact optimum
relation. More generally, if the sum of the surviving local maxima is
less than s+Q, every surviving assignment is optimal.

optima.recover uses the unary and pair regret decomposition of prices.py.
It sums parallel pair regrets. For each ordered pair of jobs it tests
the edge sum plus both endpoint regrets against s, retaining the phase
order. Repeatedly remove unsupported values at either endpoint. Induction
preserves every optimum since all these comparisons use subsets of
nonnegative costs. Apply the maxima test counting each unary once.
A false exact flag means the filter may still admit extra schedules.
Even when exact, a surviving local value may lack a global extension.
This distinction is central to [Gottlob on minimal constraint networks](https://arxiv.org/abs/1103.1604).

For an exact result drop all relations containing the full product of
their endpoint domains. Components now combine freely. Within each
connected component enumerate all products of nonempty phase subsets
up to a specified cap. Every combination is accepted iff every edge
admits the corresponding two menus in full. Products of singletons
count all schedules. Multiply component counts, maximum volumes and
numbers of maximizing products. Isolates contribute their whole domain
and one largest menu. Overflow and inconclusive filters abstain.
This step can be exponential. The certificate check itself needs no
optimization oracle.

## Sharp general threshold and a separate scheduling limit

For m≥3 take 2m coordinates grouped into m disjoint pairs. For each set
S consisting of a whole pair plus at most one extra coordinate create
a unique nonzero label S. The assignment x(S) is zero on S and labeled
S elsewhere. Add the all-zero z. On each two coordinates use exactly
the projected pairs of these assignments as hard constraints. A nonzero
entry forces the entire corresponding assignment by its pair constraints.
All other entries zero gives z. Place a regret of one on each disjoint
pair when both values are zero, zero otherwise. The m regrets sum to
one at each x(S) and m at z. Set Q=m−1 and L=m−2, giving integer costs
one and two. Now (m−1)s=Q. Every two coordinates can be covered by some
S, so z cannot be excluded by any unary and binary rules preserving
all the optima. This proves sharpness for general binary constraints
with m regret terms, even as s/Q tends to zero. It uses growing domains.

Even with three phases, the required arity of a description of all
optima can grow. Apply the three-pin construction of CURVATURE.md to
the complete graph on 2k vertices. In every optimum each triple is
determined by one bit. The cross reward for t ones is t(2k−t), maximized
exactly at k ones. With k≥2, the all-low encoding is feasible and
suboptimal, yet its restriction to any k job coordinates mentions at
most k bits, so extends to an optimum. Arity k+1 suffices by enforcing
the triple encoding via unary and binary rules, then forbidding k+1
identical bits. This is exact minimum arity on original variables, with
no auxiliaries. It does not assert that these instances admit close
price proofs.

## Bounded evidence

On 850 seeded small problems exhaustive checks of 14,561 labels and
441,168 products agreed. Component enumeration visited 11,244 products,
with 81 instances having ties for largest. Additional checks covered
1,364 encoded complete-graph bit vectors and all pairs of coordinates
for the general counterexample at m=3 through 6.

Git d6036f206787580a4b0f6d8548b43e1579589ecf yields 249 whole jobs.
Use scale 128 for both phase counts. At three phases the original
scale-64 receipt certified the price but had ceiling 2,564 versus
s+Q=122. Use all3.json from 512 projection sweeps. At four phases
reuse cert4.json unchanged.

| Phases | Optimum | s | Ceiling | Exact schedules | Distinct orders | Largest product | Tied largest | Products tested |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 134 | 50 | 51 | 8 | 8 | 4 | 2 | 81 |
| 4 | 175 | 67 | 67 | 216 | 200 | 162 | 1 | 21 |

In both cases 243 jobs are fixed. At three phases jobs 0 and 3 each
choose between 0 and 1. Jobs 160, 162, 164 and 165 must choose the
same phase from 1 and 2. At four phases jobs 66, 91, 92 each have
three choices, and job 239 has two. Job 80 can take 0 or 2 and job
81 can take 0, 1 or 2 subject to 80 being no later than 81. Fixing
80 at 0 gives the largest independent product. The 208 distinct
orders counted across the two runs (without cross-run deduplication)
all matched the final typed tree and the canonical partial tree
function. These are exact options for the specified score and observer.
No labor or runtime savings are inferred.

## Record

Sat Dec 19 18:48:53 UTC 2026 Slot 19 Vepo CLI and MCP 2bb27f6 clean. From 41fdc8ef955027e51263f33c85688786f5323589c33a43520b5472097811079f
to 55c7bd8b67687736439b5a403c075c59046e0b1f3a5141f54a48cab6745e6f97 op 3322. From saved Slot use the command above. For
oracle.py, arity.py and shrink.py in this experiment set PYTHONPATH
to absolute paths of research/delta-algebra and this directory in order
and run python3.13 -B -P. All four saved outputs matched exactly.
probe.py recorded the higher-precision search. Input cert4.json is
identical to the one retained from 127. Fresh Sol optima_review supplied
the sharp general threshold obstruction, costs unknown. The complete
graph lower bound is a separate lead derivation in the target scheduling
model.

Guarded edit, explicit sync and op log confirmed. Audited 305 retained
paths and 5 new paths including bytes and modes. Scoped CHECK_CHANGED_FILES vepo check
ran fmt only with host lockfile warning. 316 direct tests passed.
No Rust behavioral tests this gate. Next use affine structure and
the original cost to recover independent teams with no loss of optima.

Evidence manifest SHA-256 0a361d2c48839811a9bb006d99e1868efdcb41392bc66d3c8d5550c5d9f3ae89.
