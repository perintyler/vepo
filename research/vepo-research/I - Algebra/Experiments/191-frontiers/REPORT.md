# Exact lookup-table decomposition by vertex separation

Use LANES.md. Split the incomparability graph of the reported poset into two colors. A register's required number of states equals the number of cliques in its color, including the empty clique, since maximal elements biject ideals and antichains. The objective can be a sum, a common capacity or a pair of different capacities.

## Keep only live colors

Scan vertices in any order. A processed vertex remains active if adjacent to an unprocessed vertex. This is the vertex separation parameter related to pathwidth by [Kinnersley](https://www.sciencedirect.com/science/article/pii/002001909290234M). It can be large at small poset width. Two incomparable chains of length m give a complete bipartite incomparability graph. At least m processed vertices remain live just before the first side runs out, or immediately after that side finishes.

Start both counts at one. Giving vertex v a color adds the number of cliques in its already processed same-color neighborhood, including empty. Each monochromatic nonempty clique is charged at its last member. Every relevant neighbor is active, so future increments depend only on active colors. Merge identical states and discard coordinatewise dominated count pairs within each state. Carry one witness coloring per point. For unrestricted sum alone keep the smallest sum. A three-leaf star has minimum sum six but cannot fit two registers of capacity three, so scalar feasibility alone would be unsound.

frontiers.solve uses a greedy low-separation order unless given one. For separation w there are at most 2^w frontier colorings. With common cap B each keeps at most B nondominated cost pairs. Exceeding a transition budget raises OverflowError. The code memoizes clique counts of active neighborhoods. No general polynomial bound is assumed.

## The two-byte question

Run python3.13 -B -m unittest test_frontiers. Enumerated all 1,099 forward-edge orders through five vertices. Compared the entire frontier, its witnesses, sum optimum and maximum optimum with projected ideals on all 33,866 bipartitions.

For the 92 introducing jobs of d6036f206787580a4b0f6d8548b43e1579589ecf, chronological order had separation 91. The greedy order reached 10. The minimum sum is 272, attained at (80,192), in 26,654 transitions. The exact Pareto pass used 1,642,750 transitions and returned 26 points. Up to symmetry, these are all the nondominated pairs fitting two bytes.

| left | right |
| ---: | ---: |
| 64 | 220 |
| 80 | 192 |
| 96 | 180 |
| 112 | 170 |
| 128 | 160 |
| 144 | 150 |

Two registers suffice. Minimum common capacity is 150. A six-bit and an eight-bit register suffice with 52,496 one-byte entries. Tested 6,832 round trips and one seeded union per state. The output from Registers is stored as two bytes. Fourteen is the packed bit cost of this factorization.

**Even allowing arbitrarily many independent registers of at most eight bits each, fourteen bits total are necessary.** The 6,832 ideals already force thirteen. If widths sum to thirteen, take one register of width five through eight if present. Otherwise accumulate widths at most four until reaching at least five, ending at most at eight. The remaining widths sum to at most eight too. Combining each side as a product would yield two independent registers of at most eight bits each with thirteen total, excluded by the frontier. This proof concerns fixed widths and independent merge operations, not an unconstrained code.

This resolves the two-byte abstention in LANES. The greedy order on all 249 jobs has separation 21, exceeding the same scalar enumeration budget. The exact register requirement for that order remains open.

Sat Dec 19 22:54:42 UTC 2026 parent 9ebc47c413dfc2b5ae18ff739b0d5556a6a708f6696714b9b5cf774a2b95bb31 new 0bf6fd85480ab1d159b7eef8ad9081ba5a2e2e956c7fd7ca06cf46bb9efed5c9 op 3431. Clean CLI MCP 2bb27f6. Verified 496 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 514 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol frontiers_review confirmed exactness and gave scalar and width counterexamples. Next address full jobs via high-degree conditioning.

Evidence manifest SHA-256 1bf240f5de356f51f39cceab384ea5c857807b6688830eb3a6b78e93422759c0.
