# Four independent byte tables for arbitrary progress

Use the ideal-union observation in LANES and the clique interpretation in FRONTIERS. Assume finite orders, simple incomparability graphs, and one deterministic merge per register consulting only its two input bytes. This observer reports exactly the completed jobs of a down-set.

## Removing independent jobs

A job incomparable with every other job is a universal vertex of this graph. Peel all such vertices U at once. Every clique of a residual color can extend by any subset of the peeled vertices assigned that color. Hence allocating r of them multiplies the register size by exactly 2^r. We can instead reserve r bits and solve the residual problem at capacity 2^(8−r), independently of their identities.

isolates.allocate tries a bounded descent for a prescribed reservation vector. Moving v removes exactly as many cliques as there are cliques in its current same-color neighborhood, including empty. The analogous target count gives the exact increase. Minimize the sum of squared scaled counts by strict improving moves, counting cliques recursively by pivot exclusion and inclusion. This always terminates on a finite coloring space given adequate recursion and work budgets. Neither a local minimum nor budget exhaustion certifies impossibility. Clique counting and the search may be exponential.

## Lower bound by packing

Take any edge-disjoint packing of residual cliques. Start at k plus the residual vertex count, paying for the empty cliques and singletons of k colors. Within each packed clique of size m = kq + r with 0 ≤ r < k pay an additional

    (k+r) 2^q − k − m.

Indeed if its color counts are a_i, the charge before minimization is the sum of 2^a_i − 1 − a_i. Moving one unit from a larger to a smaller count whenever their difference is at least two reduces this sum, giving the displayed balanced minimum. No monochromatic subclique of size at least two can be charged twice because it contains an edge. This extends the edge-counting idea of [maximum k-cut clique inequalities](https://www.pure.ed.ac.uk/ws/files/85925951/Computational_Study_of_Valid_Inequalities_for_the_Maximum_k_Cut_Problem.pdf) to all orders of interaction. The packing algorithm is greedy and only the bound is certified.

## Evidence

Run python3.13 -B -m unittest test_isolates. Across all 1,099 forward-edge DAGs through five vertices, direct projection of enumerated ideals checked the factorization on every subset, the bound on all 254,253 three-colorings and 1,099 returned layouts at two bits per register with balanced reservations.

For 249 jobs on d6036f206787580a4b0f6d8548b43e1579589ecf, four vertices peel. For three registers the four sorted residual capacity multisets have sums 528, 416, 384 and 320. An edge-disjoint packing with 31 fours, nine fives, six sixes and one each of seven, eight and ten gives 349, excluding the last case (64,128,128). Three registers are necessary by 710,848 possible ideals. Three remain undecided.

With reservations (0,1,1,2) the search found residual sizes (256,62,65,26) in 62 moves after scoring 45,570 candidates from the all-first residual assignment. The resulting four registers have 188,18,26,17 jobs and 256,124,130,104 states. Their pair tables total 108,628 one-byte entries. The 190 greedy layout used five registers. The new layout saves one byte and one table lookup per union, with 30 bits sufficient if packed. Checked 1,000 seeded round trips and unions against exact bit masks. These counts exclude encoding, decoding, table construction and allocator overhead. This is a research codec, with no claim about native runtime.

Sat Dec 19 23:00:11 UTC 2026 parent 0bf6fd85480ab1d159b7eef8ad9081ba5a2e2e956c7fd7ca06cf46bb9efed5c9 new 920ffa4deb457bfb8824c5c1342fe43a70bc53011413916b2d03220b900cb735 op 3432. Clean CLI MCP 2bb27f6. Verified 499 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 517 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol isolates_review suggested dual bounds. Next try unequal multipliers for residual graphs.

Evidence manifest SHA-256 d5b738c7c03094f0b12bfa8c7c56d396302df857ea9aa7add68b088e0fa6f941.
