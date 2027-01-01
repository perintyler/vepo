# The exact cost of direct notices among many teams

Extend NOTICES to any fixed partition of a finite job order. Each ordered pair of distinct teams has a direct channel. Its label depends only on the current sender projection. Every team decides any proposed local insertion from its own state and the current incoming labels. The joint state is a valid ideal. Count label changes after initialization along a chosen linear extension. All valid ideals remain possible at decision time. Channels are current before each decision.

## The price of a trace

For target job j on team B and sender A, let C be its cover predecessors on A and D all its strict predecessors on A. Ignore empty C. Let p be the last job in D in the measured trace.

**Theorem.** Charge (p,B) if p belongs to C. The number of distinct charged pairs is the minimum number of directed changes.

For necessity, union the trace prefix immediately before p with the strict down-set of j minus p. This is an ideal because p is a cover predecessor. The A projection has not changed from that prefix. Now add p. Job j becomes legal and nothing changes on other teams. The A to B message must distinguish the two A projections, which are precisely the adjacent projections on the measured trace.

For sufficiency, test B's own direct prerequisites and use one veto bit per target per sending team with nonempty C. When p belongs to C, veto if any member of C is missing. Otherwise veto only if p is present but some member of C is missing. The second bit never changes along the measured trace. The first changes at p. Send a vector per directed channel, coalescing simultaneous changes.

No legal insertion is vetoed. If any prerequisite is missing, choose the latest missing prerequisite of j in the measured order. It must be a cover predecessor because every intervening job would be missing too. Its own team must veto if local. Otherwise the last sender predecessor p either is direct or is later and therefore present. The veto fires in either case. This proves correctness off the measured trace.

## Two limits

The optimum need not be simultaneous across traces. Put p and r on A, q on C and j on B, with p below j and r below q below j. On p,r,q,j the A to B channel optimally stays constant. On r,p,q,j it must change at p. A fixed protocol achieving both would have identical initial and final values yet exactly one change on the latter trace.

Delayed labels can give false approvals. In the same example with the first trace's code, complete r and q only. A stale initial message on A to B together with the current C message now incorrectly permits j. Immediate exact decisions with unrestricted delay are impossible at any crossing cover, by withholding the changing message in the lower-bound pair. Safe delayed protocols need a different liveness contract.

## Experiments

Run python3.13 -B -m unittest test_channels. Enumerated 4,522 small order, schedule and ownership combinations on up to four jobs and up to three teams. Exhaustive receiver decisions at all ideals passed 173,020 comparisons. Brute search for necessary adjacent message changes found exactly the predicted 5,008 cases.

At d6036f206787580a4b0f6d8548b43e1579589ecf split into chronological bands or seeded random assignments, one team per band. Optimize labels for chronological insertion. The direct baseline always vetoes when any local cover is missing. Replay the same optimized code on the RESIDUALS schedule too.

| teams | assignment | direct baseline | chronological optimum | other trace |
| ---: | --- | ---: | ---: | ---: |
| 2 | bands | 5 | 3 | 3 |
| 2 | random | 114 | 110 | 110 |
| 4 | bands | 15 | 11 | 13 |
| 4 | random | 202 | 189 | 189 |
| 8 | bands | 30 | 20 | 22 |
| 8 | random | 246 | 230 | 230 |
| 16 | bands | 55 | 37 | 40 |
| 16 | random | 266 | 259 | 261 |

Compared every still-pending job at every prefix of both traces with direct order legality. These are directed message updates, excluding framing, payload size and delivery cost. The protocol assumes current messages and makes no claim about safe stale reads.

Sat Dec 19 23:55:11 UTC 2026 parent fa20e2a935145aa14e3d5bfeca0016e0b5850ba1cdf8f574db25d0830fb04831 new ae2c174b8eedc2e80832d01f9bf5d7118c423081494a8eb366bf8a06df50d23a op 3464. Clean CLI MCP 2bb27f6. Verified 547 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 564 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol channels_review confirmed the current label proof and immediate delay obstruction. Next allow arbitrary stale labels safely.

Evidence manifest SHA-256 c754b5463e27916212bd87e3198a7b5f6943e5678853f77022ad9cfbab25de7f.
