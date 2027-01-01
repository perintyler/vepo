# Recompile readiness after imposing local order

Allow an offline compiler to refine a finite job poset P with any set of same-team edges whose union with P is acyclic. Call the closure Q. Require exact readiness on every Q prefix, with each recipient seeing its own ordered history and the current direct labels from other teams, each computed solely from its sender's ordered history. Independently stale labels must only delay. Count changes of directed labels over a complete legal run, with initialization free. The compiler may give up any amount of parallelism. Contrast LOCALPLAN, whose approvals must still answer the original readiness query on every P prefix.

**Theorem.** The minimum price is the least number of foreign covers after chaining each team along a common linear extension of P. This answer is unchanged whether execution chooses the most or least expensive order allowed by the selected refinement. It also holds if the stale safety requirement is dropped.

## Pointwise lower bound

Take any Q and actual order L. Add edges chaining each owner according to L, forming R. This gives exactly the same closure as doing so directly to P, because all added local edges in Q already agree with those chains. Take a foreign cover x < y in R. It was a direct requirement already in P, since a path with internal vertices contradicts being a cover.

Consider the strict R predecessors of y minus x. This is an ideal. Run it in L order, then append x. Both prefixes are legal in Q. Job y goes from unavailable to ready for Q, with its owner's own history fixed. Only x's owner's outgoing labels can change. Crucially that owner's entire projection before and after x is identical to its corresponding histories in L because R chains that owner. Thus the direct label to y's owner must change at x on the actual order L. Two successors on the same recipient cannot both cover the same x because they are chained. All charges are distinct.

## Attainment

Choose any such R as the deployed refinement. Each channel reports the last completed source of a cover to that recipient. The recipient uses its local history and the prefix of each sender chain certified by these reports to check the cover parents. This is exact when current and safe when delayed. Each foreign cover costs one change on every execution of R. Minimizing over L gives the result. The pointwise bound does not require minimization, a finite label alphabet, or the machinery of CAUSAL.

Given P's covers, chain sweeps L once. For each job retain its previous local job and original parents as candidate parents. Union their strict refined predecessor masks, then delete these ancestors from the candidates to find the covers. This costs a constant number of full-width mask operations per candidate plus result enumeration. [Aho, Garey and Ullman](https://www.cs.tufts.edu/comp/150FP/archive/al-aho/transitive-reduction.pdf) study transitive reduction itself. Here a reduction on a stricter order is also a communication lower bound before refinement.

## Counterexamples and checks

Two independent requirements a→c and b→d with owners A,A,B,B in alphabetical job order require two original notices. Order a,b,d,c and recompile. Only b→d survives. In contrast force a < b and c < d from the outset. Two notices are now unavoidable despite just one team switch in a,b,c,d and one foreign step on any longest alternating path. A ladder of n matched rungs similarly needs n notices. Counting context switches can underestimate arbitrarily.

Run python3.13 -B -m unittest test_rechain. Enumerated all natural posets through four jobs with owner partitions and all extensions. Compared 4,007 cases against CAUSAL before and after refinement, checked closures independently, and tested 63,325 current plus 63,325 potentially stale decisions by deferring the latest sends. All prices after chaining were tight and 25 were strictly below the original pointwise optimum. Replayed 4,201 changed labels.

On d6036f206787580a4b0f6d8548b43e1579589ecf, use the optimal LOCALPLAN design, flatten its reverse-peel layers in ascending job order within each, then chain each team and recompile. The chronological chain is a separate control. Verified 496,008 fresh decisions and all eight guarded compositions. Pairs counts newly ordered pairs relative to LOCALPLAN.

| teams | assignment | original minimum | chron. chain | chosen chain | height before | after | pairs |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | bands | 3 | 1 | 1 | 164 | 247 | 2464 |
| 2 | random | 104 | 97 | 95 | 171 | 210 | 2439 |
| 4 | bands | 12 | 4 | 7 | 164 | 239 | 2009 |
| 4 | random | 188 | 174 | 172 | 167 | 182 | 2183 |
| 8 | bands | 22 | 8 | 14 | 165 | 231 | 1650 |
| 8 | random | 235 | 217 | 211 | 165 | 174 | 1718 |
| 16 | bands | 44 | 17 | 30 | 165 | 225 | 1493 |
| 16 | random | 263 | 247 | 248 | 166 | 171 | 1904 |

The chosen chains reduce total notices from 871 to 778 at substantial cost to parallelism. They are feasible witnesses only. Even the chronological control sometimes does better. Optimization over the team orders and recovery of parallelism remain open here.

Sun Dec 20 01:23:29 UTC 2026 parent 816a896ccaa64aafd0780c968127ebd96fe3c024d75d225b0987e00067d2b4e1 new b2eedc87c77d2d682e16a88b58663c7af6946646be9b8d745a8c992fd4727e51 op 3501. Clean CLI MCP 2bb27f6. Verified 619 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 640 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol rechain_review strengthened lower bound to fresh only. Pilot covered same edges in different iteration orders, sorted both explicitly. Next route dependencies to recover parallelism.

Evidence manifest SHA-256 e247e957444d97c2184e96457447290e7331b597960c80e396ed328d748d570a.
