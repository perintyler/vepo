# A distance kernel for height-constrained handoffs

Keep the one-way model of OBSTRUCT. A directed change budget k forbids ordered lists of k+1 original foreign covers in which no later source reaches an earlier target. Preserve the original critical path cap H. The following search uses only distances between original foreign endpoints after initialization. It does not optimize loss of incomparable pairs.

## Longest distances suffice

Keep the ports, a common start and common finish. Use weight one on job edges and from start to each job, zero from jobs to finish, and allow the empty schedule. Store longest path distances between retained vertices, with −1 for unreachable pairs. Thus start to finish measures height in jobs. Initialize by running a DAG longest-path pass per retained source through the original job graph.

OBSTRUCT guarantees that port-only additions suffice for feasibility. For a new comparison i < j reject reachability from j to i. Otherwise update every entry by the maximum of its old value and the sum of the distances to i and from j plus one, ignoring missing paths. This is exact because a newly improved path uses the added edge once. It is the longest-path counterpart of incremental distance propagation in [temporal constraint systems](https://www.cs.vassar.edu/~hunsberg/__papers__/ecai-2008.pdf). Paths inside the original graph can pass through jobs that are absent from the matrix.

For a missing relation x < y and original foreign cover a < b, test adding x < a and b < y where still necessary. Check cycles and the height through each jump individually. With both jumps also check

    dist(start,x) + 2 + dist(a,b) + dist(y,finish) ≤ H.

There is no path using the two in the opposite order. The middle distance may have grown even though the original edge was a cover. Hence this is an exact feasibility test for the pair. Cache viable options per missing relation at a search node. For each forbidden list take the union of viable fixes for its zeros. An empty set proves infeasibility immediately. Otherwise branch on the smallest set. Monotonicity of reachability and distance justifies eliminating failed candidates permanently below that node. Search may still be exponential, and tuple enumeration costs up to the number of ordered (k+1)-subsets per node. Limits on tuple scans, closure visits or candidate assessments yield explicit abstention.

## Evidence

Run python3.13 -B -m unittest test_maxport. On 5,674 instances through three jobs per side, all 33,040 two-change decisions over positive height bounds through job count matched 432,070 reference refinements. Every positive set of jumps replayed with valid height and price. The three- and four-change application additionally uses a locked four-rung chain test.

On d6036f206787580a4b0f6d8548b43e1579589ecf all eleven open cuts from OBSTRUCT rejected two changes at the root, in 2,145 candidate assessments together. Across all 248 chronological splits use RECTANGLE for at most one, projected search for two, OBSTRUCT at larger budgets, and the generalized projected search on its remaining caps. Cuts 206 and 207 both reject three at the root and admit four in seven and six states respectively. Each cut is an alternative ownership assignment. The resulting minimum worst-case prices **at the original 164-job height** are exact.

| changes | 0 | 1 | 2 | 3 | 4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| splits | 1 | 150 | 76 | 19 | 2 |

The sum falls from 1,135 without refinements to 367. With no height cap ONEWAY attains 254. The combined run visited 2,761 projected or generic search states including the preliminary eleven probes, and evaluated 51,953 projected fixes. These counts exclude RECTANGLE tests, generic branch construction, witness scans and recomposition. Rechecked exact price and height on every returned solution, plus guarded recomposition for all eleven previously open cuts. Unit height does not preserve every legal order or the timing of jobs with unequal durations. It is worth looking for small standalone lower certificates.

Sun Dec 20 01:51:27 UTC 2026 parent f3d86fed3b2429d469f60043ab236410c0ff71a1b00669e99b625cf0cf6a4c37 new d4020a7eb44a59c1188da67a759112da4a39faf9b2e3e1c416f716f0b6611395 op 3515. Clean CLI MCP 2bb27f6. Verified 646 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 668 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol maxport_review confirmed port projection and joint height conflict tests. Generalized after three-change caps. Next seek independent small lower certificates.

Evidence manifest SHA-256 f3228dd59c7fd139ec7d8a512a7231be3fb542eb94995223f202ffc7d5589014.
