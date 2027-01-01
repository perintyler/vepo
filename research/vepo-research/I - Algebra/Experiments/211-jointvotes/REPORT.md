# One approval protocol for two schedules

Use DELAYED with positive votes. For every sender with a nonempty set C of immediate predecessors of a receiver job, let D be all sender prerequisites of that job. Require the vote to be monotone on sender ideals, true only after C and always true after D. Conjoin the votes with the receiver's local cover tests. Every approved pending job is safe even under independently delayed votes. Fresh votes suffice whenever insertion is legal. The code sends a mask of vetoes, counting a change to any number of bits on a directed channel as one event.

## Exact synthesis for this class

On each measured trace a vote switches exactly once, from completion of the last C member through completion of the last D member inclusive. A pair of switch positions is realizable iff neither first-true sender prefix is contained in the other trace's last-false prefix. Necessity follows from monotonicity. For sufficiency approve on the upward closure of the two first-true prefixes and D. All three generators contain C and none lies below either last-false prefix.

Therefore minimize the cardinality of an event set containing at least one legal pair per vote. Events are trace-indexed even if the same job triggers both. Channels optimize separately for the sum. jointvotes.minimize selects an uncovered vote and branches on adding the missing members of a legal pair. A singleton option dominates all options containing it. Every optimum extends one branch, and every branch strictly grows the event set. Memoization still has an exponential worst case in sender length. The compiler bounds candidates before filtering at 200,000 and search states at 100,000 across channels per design. The constructed masks attain the optimum since dropping any unused event would otherwise improve it.

## A price for schedule uncertainty

Use four incomparable sender jobs. Take orders c x d y and x c y d. Require a vote for x alone, one for y alone, and a third with C = {c}, D = {c,d}. For example give the third target immediate parents c and an intermediary on another team depending on d. Measure the sender to target channel. The first two votes force two changes on each order. To avoid a third change, the flexible vote must turn on at x on the first trace and at y on the second. Then the same prefix {c,x} needs opposite votes. Five changes suffice with the flexible vote c AND (x OR d). Enumeration of all 168 monotone Boolean functions confirms five versus four. This separation concerns the specified vote class.

For one to three independent sender jobs, fix the first order by renaming, try every second order and all nonempty C contained in D. Exhaustive truth tables agree on 125 sets of legal pairs. Direct products agree with the optimizer on 8,051 three-vote instances with repetition, none showing a strict gap.

## Git replay

On d6036f206787580a4b0f6d8548b43e1579589ecf use CHANNELS assignments. Each row uses one design on chronological and RESIDUALS orders. Both counts equal independently recomputed unrestricted DELAYED lower bounds for their respective traces. Thus these designs also minimize worst cost on the pair. The two-order theorem alone would only give a sum guarantee within the vote class.

| teams | assignment | chronological | reordered | pairs examined | search states |
| ---: | --- | ---: | ---: | ---: | ---: |
| 2 | bands | 3 | 3 | 3489 | 4 |
| 2 | random | 110 | 109 | 342 | 112 |
| 4 | bands | 12 | 12 | 3639 | 75 |
| 4 | random | 195 | 193 | 821 | 236 |
| 8 | bands | 22 | 22 | 2131 | 458 |
| 8 | random | 241 | 238 | 773 | 335 |
| 16 | bands | 44 | 45 | 1151 | 288 |
| 16 | random | 264 | 264 | 413 | 452 |

Checked all 498,000 fresh pending decisions on these prefixes. Correctness extends to unseen ideal states by construction. No cost guarantee on other orders, payload, or delivery latency. Run python3.13 -B -m unittest test_jointvotes.

Sun Dec 20 00:07:37 UTC 2026 parent 24bbd2fdc112d94f42db7fd21bb8e5282282dbf462efae461602ee4629c688db new e924311079b62580812c5c80ee9f595329a3c2fb07e01ad2050ad4414bb271d9 op 3468. Clean CLI MCP 2bb27f6. Verified 556 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 574 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol jointvotes_review found the strict conflict. Next allow history at the sender.

Evidence manifest SHA-256 f88f80f19ca8c891d09adaccc1db4525ad830abbd88b7ee10b47776637faea7f.
