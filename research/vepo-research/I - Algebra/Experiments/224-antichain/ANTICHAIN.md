# Regrouping can restore independence at the same price

Use FLEXIBLE scheduling refinements but let the grouping itself vary. Require one grouping that works for all linear extensions of a selected refinement. Keep all undominated pairs of group count and transitive order. One state dominates another if it uses no more groups and requires only a subset of its comparisons. Strictly smaller orders retain more interleavings, cannot increase height and introduce fewer new comparisons.

## Complete enumeration

Build the GROUPING pair compatibility graph on distinct votes within each channel. Each group is a clique, so components separate the partition choices. First compute the minimum number of cliques per component, ignoring joint compatibility. Use these numbers to reserve budget for all unprocessed components.

Process one component at a time. Pick a vertex with few neighbors and try **all** cliques containing it, then partition the remaining vertices. For each completed component partition add the universal witnesses from FLEXIBLE, branching on maximal original deadline elements, closing transitively and rejecting cycles. Keep only undominated states after each whole component. The implementation prunes a partial witness closure also when a completed competitor at that same component boundary already dominates it.

Each feasible final refinement supplies an enumerated partition and witnesses whose closure lies inside it. Dominance is safe because any future witnesses compatible with a stronger order are also compatible with a weaker one, yielding a closure contained in the original result. Hence every minimal answer survives. For the same reason an added constraint from one channel may help another without affecting completeness. This is an antichain of orders and prices, not a decomposition into independent schedules.

Trying only maximal cliques is unsound here. For independent a,b the windows with C=D={a} and C={b}, D={a,b} admit one group by enforcing b before a. With budget two the two singletons also preserve the original poset, a separate minimal answer. STUCK uses maximal choices only for its graph lower bound.

The algorithm is exponential. It bounds clique-generation and witness-recursion calls, excluding initial pair tests, subset comparisons, and work within calls. A limit exit certifies nothing. Avoiding repeated graph transposes by keeping only maximal original deadline jobs speeds up the inner logic without restricting witnesses. Every chosen deadline element has an original maximal element weakly above it.

## Evidence

Run python3.13 -B -m unittest test_antichain. On independent sources with direct target subsets the oracle groups votes by identical last-job signatures across all linear extensions of each source order. Since C=D, that is the minimum robust group count. Compare all undominated order-price pairs. Among 127 three-source designs and 40 seeded four-source designs the implementation finished 162 with 2,412 matching frontier states. Five four-source designs reached the 100,000-call cap. Those inputs remain unresolved by this implementation.

On d6036f206787580a4b0f6d8548b43e1579589ecf fix the globally optimal STUCK price per assignment. Enumerate all minimum-price robust fixed-group refinements, retaining the minimal orders. Each row had a state attaining both minimum height and minimum lost pairs. Original height 164, original incomparable pairs 2,805. Replayed one order from each reported point through online batching and complete guarded-plan composition.

| teams | assignment | price | states | calls | height before / after | pairs lost before / after |
| ---: | --- | ---: | ---: | ---: | --- | --- |
| 2 | bands | 3 | 1 | 97 | 164 / 164 | 93 / 93 |
| 2 | random | 104 | 8 | 90370 | 173 / 171 | 243 / 231 |
| 4 | bands | 12 | 1 | 204 | 164 / 164 | 113 / 65 |
| 4 | random | 188 | 16 | 4907 | 167 / 167 | 319 / 297 |
| 8 | bands | 22 | 4 | 423 | 167 / 165 | 256 / 186 |
| 8 | random | 235 | 8 | 284 | 165 / 165 | 666 / 666 |
| 16 | bands | 44 | 4 | 275 | 167 / 165 | 153 / 135 |
| 16 | random | 263 | 2 | 40 | 166 / 166 | 237 / 237 |

The prior grouping was recovered from a representative price-optimal order. Regrouping improves lost pairs on five assignments and depth on three. A remaining question is whether allowing the grouping to depend on the actual interleaving can preserve even more freedom.
