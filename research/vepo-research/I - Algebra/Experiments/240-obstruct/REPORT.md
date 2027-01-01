# A fixed-parameter optimizer for one-way readiness

Given an arbitrary producer ideal and its complement, add acyclic within-team constraints. Minimize critical path length and then newly ordered pairs subject to a cap k on the worst directed approval price of TRIANGULAR. Optionally require a maximum height and stop at the first feasible answer. This permits parallelism and grouped approvals. The parameter is the number m of original foreign covers F.

## Monotonicity and projection

For any current refinement Q, the price equals the maximum size of a subset of F inducing an acyclic digraph under the following arcs. From cover (a,b) to distinct cover (c,d), draw an arc if a precedes d in Q. Opposing arcs form a cycle. Equivalently this is m minus a minimum feedback vertex set. This uses the alternating-cycle principle for [uniquely restricted matchings](https://cris.haifa.ac.il/en/publications/uniquely-restricted-matchings/), with a fixed set of allowable diagonal witnesses.

Indeed take a triangular certificate with matched producers and consumers in an order where each earlier row lacks each later producer. For each matched pair choose a foreign edge from an original-cover plus local-constraint path. It crosses exactly once. Replacing each producer by that edge's source and each consumer by its target preserves every required zero since a contrary comparison implies the original one. Hence distinct endpoints survive. Conversely topologically order an acyclic subset of F. No later source is related to an earlier target. This is the required triangular witness.

Thus measuring the transitive cross relation on original cover endpoints alone is exact. Adding local precedence can only add arcs and can never increase worst communication. This does not hold for arbitrary zero-to-one changes of the incidence matrix, where new diagonal witnesses may be created.

## Complete branching

Compute the price on the projected closure. If above k, keep the first k+1 pairs of a triangular witness. Any feasible refinement must fill at least one of the zeros from a later producer x to an earlier consumer y. Branch on these zeros and on a crossing cover a→b in F by imposing x ≤ a and b ≤ y locally. Reject cycles and deduplicate closures. A path in any feasible completion provides at least one such branch entirely inside the completion. Recompute certificates after every step.

Each branch adds a strict local comparison between original ports and at least one new foreign comparison. Depth is at most twice the number of unordered pairs among m objects. Branching factor is at most m times the number of pairs among k+1 objects. If k ≥ m there is no branching. Union-price computation has at most 2^m states. This proves fixed-parameter tractability apart from polynomial operations on the full job order for closure and height. Height and loss are monotone, so an incumbent prunes all unimprovable descendants. A cap reports an inexact answer. In feasibility mode success certifies existence only.

## Evidence

Run python3.13 -B -m unittest test_obstruct. All 5,674 small inputs of RECTANGLE, 432,070 pairs of local refinements and 22,194 budgets. Computed exact reference costs by taking the worst distinct row deadlines over all producer orders. The search agreed on feasibility, height and pair loss in every case, visiting 57,400 closures.

On d6036f206787580a4b0f6d8548b43e1579589ecf impose original height 164. At eight sample cuts, optimize notices by ascending budget with early stop and replay the recovered schedule against the guarded target. Loss is for the returned witness and may be reducible.

| cut | original worst | minimum at 164 | additional pairs |
| ---: | ---: | ---: | ---: |
| 1 | 1 | 1 | 0 |
| 31 | 4 | 1 | 385 |
| 62 | 5 | 2 | 412 |
| 93 | 5 | 1 | 289 |
| 124 | 4 | 1 | 133 |
| 155 | 5 | 2 | 91 |
| 186 | 5 | 1 | 185 |
| 217 | 5 | 2 | 59 |

Extending to all cuts, RECTANGLE supplies a lower bound of two wherever the single signal is impossible at original height. In 15,415 visited closures including the samples, 236 of 248 cuts finished under the 1,000-state per-budget cap. Counts at 0,1,2,3 changes were 1,149,76,10. Cut 187 at one change also capped but RECTANGLE independently supplies the attaining order. Cuts 37, 146–148 and 203–209 remain open at two changes. Do not compare partial totals against the full baseline. Better obstruction choice and pruning are needed.

Sun Dec 20 01:47:46 UTC 2026 parent bd400661bd5acea22845073a189f94424f42ac116e91ed72198540d29bffed30 new f3d86fed3b2429d469f60043ab236410c0ff71a1b00669e99b625cf0cf6a4c37 op 3513. Clean CLI MCP 2bb27f6. Verified 643 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 664 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol obstruct_review confirmed tightening and fixed endpoint bound. Corrected empty-insertion list versus tuple pilot assertion. Next project distances to resolve search caps.

Evidence manifest SHA-256 b8bd032759b6d23146b80a610ba6d86ebae7de730f0bf0e8dda462dbf1fdc10b.
