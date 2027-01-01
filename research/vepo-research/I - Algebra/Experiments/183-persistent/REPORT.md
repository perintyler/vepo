# Persistent reuse has a canonical form

Keep the independent checks and disjoint write blocks of PREFLIGHT.md. Require the bypass mask to grow monotonically as the completed ideal grows. This is a property of recovery evidence. The tag itself must still respect union.

**Dominance theorem.** Every such protocol can be replaced, with no more labels, by one specified by a subset S of checks. Bypass each completed check in S and all checks of each block where a first write has completed. The replacement bypasses a superset at every interruption. Its decoded masks merge by bitwise union. The encoded labels may need a different operation.

Let f denote the tag, ordered by its induced join. Let J_i be the largest ideal missing check i. First enlarge the decoded mask to include i whenever f(I) is not below f(J_i). This is sound by inclusion. If an original bypass did not pass this threshold, I union J_i would have the tag of J_i but monotonicity would force the bypass to persist there, a contradiction. The thresholds commute with union. This step also works for arbitrary precedence when each check has a unique first job.

Put i in S exactly when its singleton check passes the threshold. Until any write in its block, I lies inside J_i augmented by that check. Hence the threshold is passed exactly for the completed checks of S in inactive blocks. In an active block enlarge to every test in the block because all were needed.

For c individually retained tests in a block of m files this protocol uses

    r(m,c) = 2^c + [c < m]

possible masks, and all products across blocks occur. To see that the final enlargement does not increase the label count, realize each partial mask by just its checks. In a partly retained block realize a full mask by performing all checks and all first writes. In a fully retained block all checks suffice. These representatives already have precisely the desired threshold masks, since every first change must be bypassed and no missing test can be. They have pairwise distinct original labels. This proves the bound even with later file-local reverts. In particular the product of the factors is the exact minimum for requiring specified checks at the all-tested cut.

## Optimizer

A nonnegative gain per check can include all workload events where it finished and its block has no writes. For fixed c select the c highest gains in that block. Choose one option per block, bounding the **product** of radices by the label budget. This resembles [multiple-choice knapsack](https://ideas.repec.org/a/inm/oropre/v27y1979i3p503-515.html). persistent.optimize keeps exact integer products, removes prefixes dominated by smaller products with at least as much gain, and accounts for the mandatory factor two of every unprocessed block. It returns an optimal mask and a mixed-radix codec. State and transition caps raise OverflowError. The frontier can grow rapidly. Zero gains may result in additional tied optima.

Run python3.13 -B -m unittest test_persistent. Enumerated 6,836 direct mask homomorphisms at check and write generators over eight small block patterns. All 54 budget optima with seeded weights agreed. Checked 85,366 unions including literal mask equality.

## Historical workload

Use the 133 equitable blocks of EQUITABLE.md at d6036f206787580a4b0f6d8548b43e1579589ecf. First perform all 432 absence checks. Then sample a possible interruption at each of the 250 first-parent cuts, each once. File i gains one per stop strictly before the first write in its block. The same code must handle arbitrary ideals outside this workload as well.

| bits | most checks at preflight | checks selected for workload | additional guards bypassed | remaining recovery guards |
| ---: | ---: | ---: | ---: | ---: |
| 133 | 0 | 0 | 0 | 47,876 |
| 134 | 1 | 1 | 234 | 47,642 |
| 144 | 18 | 18 | 4,212 | 43,664 |
| 160 | 46 | 45 | 10,353 | 37,523 |
| 192 | 100 | 90 | 20,878 | 26,998 |
| 256 | 196 | 186 | 38,172 | 9,704 |
| 432 | 432 | 432 | 47,876 | 0 |

At 134 bits PREFLIGHT could bypass 133 tests before any write if forgetting were allowed. Persistence restricts this to one. Verified mask counts at all stops per budget, and exact composition at four stops per budget. These are totals over alternative interruptions. They exclude the original preflight work, dispatch cost, file operations and wall time. There is no claim this workload or block arrangement is globally optimal.

Sat Dec 19 22:27:35 UTC 2026 parent c5405401915eb18027bf6f2aea8631b0eeaf6bfd25f0a0b678432743e7aec246 new d7d75f6735c8eb02b4589033218a0b6cd7998b21ba9f93cc02db36d23d81076b op 3417. Clean CLI MCP 2bb27f6. Verified 472 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 490 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol persistent_review confirmed pointwise domination and factor product independently. Next co-design blocks with the recovery workload.

Evidence manifest SHA-256 c133ed70a69964f2b341b93da6f509de504ace3f853b7f393eb74b988f4b7686.
