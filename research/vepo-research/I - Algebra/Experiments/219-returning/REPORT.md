# Certify the online optimum without solving a joint cover

Use CAUSAL on any legal order. Consider a directed channel from A to R. For each R job j with A cover parents C, write D for all its A predecessors. In A's local word let d be the last D job. For each p in C consider the interval from p to d inclusive.

A return for p by d means some A job u completed by d has p < x < u for a job x outside A. foreign_paths precomputes masks of returning ancestors. A running union over the sender prefix then tests all p at once.

## Exact marginal price

If every other channel is free, the minimum changes from A to R equal the interval stabbing number after dropping the intervals having a return. One causal policy achieves this marginal optimum on every order.

For necessity take the strict predecessors of j and union the downward closure of the measured sender prefix through d. This ideal enables j and contains precisely the desired A prefix on that sender. It does not contain j since the prefix itself precedes j. No foreign job at or above p occurs. Such a job in the prerequisite part would contradict the cover, and in the added part would give a return. Realize the ideal by restricting the measured order. Delete the upper cone of p. Only A loses work. A stale label from just before p now suffices to mimic the ready view if the interval goes unpaid.

For sufficiency every other channel reports all completed jobs and their predecessors. R knows its own downward closure too. At d a returned parent is therefore already proved by someone else on fresh views, even if x belongs to R. Whenever an unreturned parent is still unreported at a deadline, report the closure of all A completions. Every fact persists. This is causal since all tests use the prefix through the current event. The intervals that caused sends are disjoint by the earliest-deadline argument of ONLINEVOTES. For multiple parents at the same deadline keep the latest unreturned one.

These prices add as a lower bound, since each charges a different channel. They need not be jointly attainable. In order p,f,u,r,q,j require p before f before u, r before q, and p and q before j. Give p,u,r to A, f to B, q to a third team and j to a fourth. The four non-target or q-to-target forced changes give the marginal sum four. Proving p requires a further change from A or B to the target. Put q instead on B and the mandatory q transmission can prove p, reaching four. Thus neither the sum nor the positive vote upper bound alone always gives the answer.

## Certifying every order at once

Keep all intervals for the ONLINEVOTES upper bound. At each deadline only the last direct parent matters for this bound. An order returning that last parent exists exactly when

* some p in C returns through some A job u, and
* some maximal member d of D outside C is not below or equal to u.

Indeed u cannot be in D by the cover. So u must occur strictly before d, which then cannot lie in C since p was last there. Conversely order the rest of C before p. This is consistent since p is maximal in D. The specified d cannot reach any other member of D or u after these additions, since even using an added edge would require reaching a different D member first. Place all other D members and u before d. Every linear extension of this augmented order gives the witness.

If no such triple exists for any vote, the marginal lower bound matches online batching on **every** legal order, hence also on every panel. This gives a polynomial sufficient test even though general synthesis is Σ₂ᴾ-complete. Finding a triple only means this test abstains. Other votes may still force the interval.

## Results

Run python3.13 -B -m unittest test_returning. Across all naturally directed graphs and assignments up to renaming through four jobs, all legal orders plus both six-job examples and their orders, checked 4,875 cases. At 5,729 channel comparisons the marginal price matched DELAYED after allowing every outside channel to transmit freely. The structural criterion matched the union over orders. One case had strict lower bound and one strict upper bound.

On d6036f206787580a4b0f6d8548b43e1579589ecf, CHANNELS assignments, both chronological and RESIDUALS orders had zero returns of last direct parents. The marginal sum, DELAYED and ONLINEVOTES prices agreed throughout. The third numeric column counts votes with a structural obstruction over arbitrary orders.

| teams | assignment | votes | possible | price by order |
| ---: | --- | ---: | ---: | --- |
| 2 | bands | 5 | 0 | 3 / 3 |
| 2 | random | 126 | 1 | 110 / 109 |
| 4 | bands | 20 | 0 | 12 / 12 |
| 4 | random | 215 | 1 | 195 / 193 |
| 8 | bands | 38 | 0 | 22 / 22 |
| 8 | random | 250 | 0 | 241 / 238 |
| 16 | bands | 62 | 0 | 44 / 45 |
| 16 | random | 270 | 0 | 264 / 264 |

Thus six designs admit a universal optimum certificate. For the other two, dropping one interval per obstructed vote can decrease the optimum by at most one, so the online overcharge on any order is at most one change. This does not yet prove a loss on either workload. The interval method is inherited from ONLINEVOTES. The return test identifies exactly which individual sender obligations survive when all other evidence is free.

Sun Dec 20 00:38:09 UTC 2026 parent 5798169393707db21656f7f813e370c7070e24f31b6bd1278e49d07932b297a8 new 17786ce9788a1a57d99c85b9076dbaae988cfd1d42ac901d4bdb19b31ac87b39 op 3480. Clean CLI MCP 2bb27f6. Verified 580 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 598 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol returning_review established the structural equivalence and warned that other obligations can still force a send. Next resolve the two Git exceptions.

Evidence manifest SHA-256 4e5893feb5a7251c2b66e6a361f3bdaee834c8abcaeee9328381648f11582004.
