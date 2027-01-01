# Factoring the recovery of concurrency by whole routes

Keep the problem of UNORDER. Instead of guessing individual edges, price each path by the **partial order** it would impose. The same algebra composes successive sections and independent requirements.

## Path algebra

Use the finite interval of orders between P and R. Join is transitive closure of union, associative, commutative and idempotent with identity P. It is well-defined because R already contains every relation and is transitive. Lift this to antichains by taking union and pruning larger orders for addition, and all pairwise joins with the same pruning for multiplication. Zero is the empty family and one is the singleton containing P. Equivalently these represent upward closed sets. Addition corresponds to union and multiplication to intersection, since a common upper bound lies above the join. This gives the distributive laws directly. Compare the general semiring framework for [algebraic paths in Mohri](https://cs.nyu.edu/~mohri/pub/jalc.pdf). Here the costs are future scheduling constraints and multiplication also handles concurrent demands.

Use a DAG with exactly F as foreign edges and all forward local pairs in R. A foreign edge costs P, a local jump costs P with that jump imposed. Traverse in topological order for each foreign P cover outside F. Accumulate antichains of paths from its source at each vertex. The implementation fuses each local section with the following foreign edge, permitting empty sections and one final local jump. Collapsing consecutive local moves can only weaken their cost. Never use foreign edges from a cost label for routing. They can include the very demand being bypassed.

At any common endpoint a smaller label dominates because the same actual suffix is available and join is monotone. The product of all terminal families gives exactly the minimal feasible orders. Indeed each selected route guarantees the original cover has a bypass, and only local relations were added. Conversely the routing lemma for UNORDER yields paths inside any solution, so their joined cost is contained in it. This deals with possible shared shortcuts between demands without assuming additive edge costs.

For optimization, search the product implicitly. Skip rows with a route already implied. Branch on a small unsatisfied row, comparing joined closures for dominance again. Identical closures share remaining obligations. Height and number of new pairs are monotone, giving safe pruning with a feasible incumbent. Search counts exclude the path generation phase. Limits apply separately, returning an explicit inexact result on overflow.

## An exponential single demand

Use d+1 successive teams. The first has a source, then two departures. Each intermediate team has two arrivals followed by two departures. The last has two arrivals and the sink. Give P just the two matched foreign edges in increasing order across each of the d boundaries, plus the direct source to sink demand. The local chains retain every matched edge as a cover since the later departure goes to the later arrival. They remove the direct demand. Every collapsed path chooses one of two matched edges per boundary. Its closure adds just one local comparison in each team, connecting its chosen entrance and exit, as no path can return to a team. Distinct choices thus give incomparable labels. All 2^d survive. For d from one through eight checked all resulting cardinalities, ending at 256 labels from 766 transitions. Polynomial behavior on the following inputs is not a general bound.

## Evidence

Run python3.13 -B -m unittest test_routefamily. On UNORDER's 4,399 cases compared both objective and the entire minimal family against enumeration of 33,003 allowed subsets. All matched. Repeated the guarded replay and cover checks of UNORDER on d6036f206787580a4b0f6d8548b43e1579589ecf. The two capped solutions were already optimal for the fixed R and F. The path method proves both within budget.

| teams | assignment | notices | height | new pairs | cut states | path transitions | product states |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | bands | 1 | 165 | 115 | 7 | 12 | 7 |
| 2 | random | 95 | 178 | 343 | 370 | 437 | 77 |
| 4 | bands | 7 | 166 | 241 | 30 | 36 | 14 |
| 4 | random | 172 | 170 | 491 | 20000 capped | 2534 | 97 |
| 8 | bands | 14 | 167 | 493 | 31 | 63 | 27 |
| 8 | random | 211 | 170 | 443 | 20000 capped | 2340 | 41 |
| 16 | bands | 30 | 168 | 407 | 4361 | 127 | 162 |
| 16 | random | 248 | 165 | 496 | 2426 | 1335 | 32 |

Dominance tests and the cost of manipulating closures are outside these counts. No timing claim. A stronger optimization would choose the team orders themselves, since even the chronological control can have a smaller price.

Sun Dec 20 01:28:22 UTC 2026 parent edc6e0e23200a0dcbb8d2b283f8658fca5e20fa949af127b1e4887b16b951477 new ae3afc3f07d2fb3f13b63637ac93fa229fd5e83c1d99925171d71f0302b53583 op 3505. Clean CLI MCP 2bb27f6. Verified 625 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 646 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol routefamily_review checked dominance with forbidden inherited edges and gave a bridge construction. Next optimize chain orders themselves.

Evidence manifest SHA-256 5aeed8bb508a852c72d4c0d226fd440633fb9de998f97f4865dbff147fc68ff2.
