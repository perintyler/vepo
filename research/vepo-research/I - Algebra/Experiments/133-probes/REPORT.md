# Discovering autonomous teams when the cost is private

Let W be the nonempty set of minimizers of a sum of unary and pair costs
on finite domains. The cost is quadratic in the one-hot labels. Allow
hard pair constraints by sufficient finite penalties. A learner does
not see the cost. It gets one winner maximizing an additive preference.
Ties are arbitrary. It must partition jobs as finely as possible so
teams can select any winning projections independently.

**O(1+r²) queries suffice**, where r is the affine dimension of one-hot
winners. The worst-case bound in r is tight. Outside the oracle the
algorithm uses polynomial bit operations for explicit domains.
Use probes.discover(sizes, choose) as in TEAMS.md without supplying
any cost tables. Run python3.13 -B -m unittest test_probes here.

## Finding couplings

1. Run the packed normal queries of TEAMS.md. Keep the returned sample
   of winners, its first element o, and the reduced basis of winner
   differences. Connect the jobs in each reduced row. This is the finest
   partition preserving the difference span V by block projection. Every
   true factorization respects these connections. Fixed jobs stay alone.
2. For a current active block B, project the sampled differences from o
   to B. Keep an independent spanning subset, retaining the corresponding
   actual assignments. Try inserting each such assignment on B into o.
   Test membership by maximizing exact coordinate agreement. For a
   partial assignment, this same preference on specified jobs tests
   extendibility. A perfect score is necessary and sufficient.
3. If a single insertion fails, start with the B assignment alone,
   which extends by its sampled winner. Pin other active blocks to
   o in an arbitrary prefix order. The full prefix fails. By binary
   search find the first block C that changes success to failure. Merge
   B with C and process the new block. Passing blocks that are unchanged
   need no retest.
4. When every surviving block passes, test all pairs of retained
   insertions from distinct blocks, leaving the rest at o. Merge on
   failure. Test the directions of the blocks as they were before this
   last stage. Skip tests whose jobs are already joined.

Step 3 needs just one partner. Compare conflict-finding strategies
such as [Junker's QuickXplain](https://ocs.aaai.org/Library/AAAI/2004/aaai04-027.php).
If C belonged to a different true team from B, take an extension of
the preceding prefix and replace C's entire true team by the projection
of o. All earlier pins outside B are origin values. This would extend
the failing prefix, a contradiction. Thus each merger is necessary.
A passing block can reuse its previously tested insertions, which are
actual winners independent of the bookkeeping partition.

## Why pairs finish the proof

Let u and v be the two retained differences supported within their
respective blocks. Before the last stage o, o+u and o+v are winners.
If the two blocks belong to different teams, o+u+v is a winner too.
Therefore failure forces a merge. Success certifies that the alternating
sum of the four costs is zero. This alternating sum equals the mixed
bilinear form of the unknown quadratic.

For any two different final teams every crossing basis pair has been
tested successfully. The projected difference bases of the pre-final
blocks span the corresponding parts of V, since earlier unions
preserve projection invariance. By bilinearity there are no mixed
interactions on V across final teams. Cost on o+V therefore separates
by team. Every recombination of winner projections belongs to this
affine space and is a valid assignment. Each projected winner minimizes
its component contribution or swapping in a cheaper one would improve
a winner. All recombinations are optimal. The returned partition is
autonomous and every true product partition coarsens it.

## Query count and limits

There are at most r active initial blocks because their nonzero
projected spaces sum directly. The sum of their dimensions is r.
The affine step uses at most 2r+3 queries. The first insertion tests
use at most r probes initially and at most r more per merge. There
are fewer than r such merges when r>0. Each takes at most ceiling
log2(r) prefix probes. At most r(r−1)/2 final pairs remain.
For the matching lower bound, split n Boolean jobs in two, permitting
at most one selected job per half. Add a possible forbidden cross pair.
Quadratic penalties suffice. A single deletion changes the product
partition, and each reply on the base rules out at most one deletion,
as in HIDDEN.md. The base has affine rank n, so Ω(r²) calls are necessary
even for bounded error. This concerns discovering the partition. The
algorithm does not list every winning projection.

## Checks

On 2,100 seeded instances, 46,701 assignments and 94,822 partition
decisions agreed with the known-energy solver. There were 13,161 unary
calls including 116 prefix probes. Dedicated regressions cover individual
insertion failure, pair failure, forced dependence and constant domains.

For Git d6036f206787580a4b0f6d8548b43e1579589ecf the query oracle uses
the certified OPTIMA.md relations to answer preferences. The learner
sees the full 249 jobs and all phases, with no cost or support tables.
The two synthetic controls use the closed-form oracles of TEAMS.md.

| Model | Rank | Basis | Single | Prefix | Pair | Total |
|---|---:|---:|---:|---:|---:|---:|
| Git, three phases | 3 | 6 | 3 | 0 | 3 | 12 |
| Git, four phases | 10 | 14 | 11 | 2 | 39 | 66 |
| 36 canceling pairs | 36 | 39 | 36 | 0 | 630 | 705 |
| 40-vertex balanced cut | 39 | 43 | 39 | 0 | 0 | 82 |

All partitions matched TEAMS.md. On Git the three-phase free team sizes
are 1, 1 and 4. At four phases they are 1, 2, 1, 1 and 1. All 203
partitions of the six varying jobs were checked independently per case.
Query counts measure access to exact optimizers. These examples do not
include wall time or communication with human authors.

## Record

Sat Dec 19 19:11:19 UTC 2026 Slot 19 clean CLI and MCP 2bb27f6. From 220779940fb0c707233adf349bfc2038c07c75c8529ebef57c15a14134776429 to
035b936a17371672325387aebae47ad27cf994c2d24835f5d0b0a0f502e0e095 op 3332. From the saved Slot with PYTHONPATH set to
research/delta-algebra and this experiment (absolute, in order), run
python3.13 -B -P on oracle.py, large.py and panel.py. Saved outputs
matched. Fresh Sol probe_review confirmed the insertion and spanning
tests, proposed batching the mixed tests and independently supplied
the forbidden-distance obstruction. Costs unknown. Binary prefix
partner discovery by lead. Next implement batch probes and then the
stronger full-membership lower bound.

Guarded batch, sync and op log. Immutable bytes and modes checked for
322 retained paths and three new paths. Scoped CHECK_CHANGED_FILES
vepo check ran fmt only, lockfile advisory. Direct 335 tests passed.
No Rust behavioral tests in this gate.

Evidence manifest SHA-256 7ed4301cfad588c01bdd9f706a189a4d8da97733f9b80e9f05e0a21edcb12596.
