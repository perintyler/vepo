# A bad order is short. Finding one is NP-complete.

Fix one receiver's incoming cut masks in CAUSAL. Measured local prefixes report the closure of the prefix through the last marked edge, or nothing initially. Unseen histories report all completed local jobs with their prerequisites. Is there a legal ready prefix where even current labels fail to prove readiness? This is NP-complete with two measured orders, fixed precedence height four, one target and three marked events to that receiver. Validity is coNP-complete. Stale safety already follows from truthful facts.

## Clause construction

Start with a nonempty CNF with distinct variables per clause. Add the positive literal u and negative literal ¬v to every clause, using the same two fresh variables everywhere.

* There is a job p. For each literal occurrence create an entry and an exit on the variable's team. Both require p. Each exit precedes the next entry around that clause's ring. There is no fixed entry-to-own-exit edge.
* The owner of p also has an anchor after every occurrence and an independent y. Another team has w after y. The only receiver job j requires p and w.
* Measure two orders. Set all variable bits to zero in one and one in the other. Local variable words process clauses in input order. Within an occurrence, use entry then exit for a false literal, exit then entry for a true one. The owner of p processes p, anchor, y in that order.

For any assignment the local orders together with precedence are acyclic exactly when every augmented clause is true. No cycle can cross clauses since the only cross-clause occurrence edges go forward. Within a clause, a reversed occurrence breaks the directed ring and no alternative path remains. The p team and the final jobs cannot introduce a new cycle. Thus both measured orders exist, one satisfying each clause via ¬v and the other via u. The fixed precedence alone has a longest chain p, exit, next entry, anchor.

Mark the first edge in u's one word and in v's zero word, and mark the sole w event. Both measured orders pass. At any ready history w proves itself and y. To hide p, the p team must still be on its measured word and have finished y, so the anchor and all occurrences are complete. Every variable team must have followed a whole measured word, since otherwise it reports evidence of p. The dummy marks pin u to zero and v to one. The ring argument now forces a satisfying assignment of the original formula. Conversely any such assignment with these pins gives a legal ready prefix revealing only w and y. A guessed prefix is polynomial to check by direct replay. This proves the claim.

The cost of checking a particular interleaving differs from the cost of finding a bad one. Compare the use of order consistency in [Gibbons and Korach, Testing Shared Memories](https://doi.org/10.1137/S0097539794279614). Here there are no read values to explain. The binary choices are projections of two legal schedules and the observer tests whether received facts justify an insertion.

## Extracting the failed execution

Given precomputed exact CAUSAL rows, checkplan.violation takes an unhit row. For each represented sender the longest trie word in the row recovers the entire filled prefix, since the row includes its final edge. Take their downward closure and try adding each candidate receiver job's strict prerequisites. For the originating job this recovers exactly the stable set, since fills and downward closure were the only additions. Topologically merge with the recovered local orders and replay the supplied cuts. Return a ready job and a legal word on which evidence is missing. The extraction after row enumeration is polynomial. Row enumeration itself may be exponential.

## Evidence

Run python3.13 -B -m unittest test_checkplan. Exhausted all 255 nonempty sets of nonempty distinct-variable clauses on two available variables and sampled 40 more formulas on four variables with seed 217. For each tested ordinary assignment checked interleaving existence against clause evaluation. All 1,654 comparisons matched. Of 295 plans, 134 had a missed proof. All returned witnesses passed direct replay. All fixed DAGs had height four.

On d6036f206787580a4b0f6d8548b43e1579589ecf the eight CAUSAL designs passed. Removing each selected event individually produced 1,615 legal counterexamples covering 198,599 job steps. These are separate mutations, not independent histories. The witnesses certify inclusion minimality. Minimum price still relies on the CAUSAL optimizer.

| teams | assignment | mutations | longest returned history |
| ---: | --- | ---: | ---: |
| 2 | bands | 6 | 125 |
| 2 | random | 219 | 245 |
| 4 | bands | 24 | 185 |
| 4 | random | 387 | 244 |
| 8 | bands | 44 | 215 |
| 8 | random | 435 | 243 |
| 16 | bands | 81 | 231 |
| 16 | random | 419 | 243 |

Sun Dec 20 00:30:14 UTC 2026 parent 561ee99d43516449818facebab55d698d2e61ed1f8acb8b8fd253b974ebbd8ed new 24bd59a2e486273b586e53b8856f7a4f0e53e95bc3bf3ffcb48a62264b1bb071 op 3476. Clean CLI MCP 2bb27f6. Verified 574 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 592 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol checkplan_review confirmed the clause cycle argument. Next address the complexity of unrestricted synthesis.

Evidence manifest SHA-256 b1c69d5b2936b0ceaa671ad61309fa12b1466786640b60440b6c6b7656042d93.
