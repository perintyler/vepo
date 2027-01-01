# Ordered partitions govern bulk transport under a deadline

Use GUARDS.md and EIGHT.md with r≥2 guarded roots. Each region has at least two required input values and two output values, all at proper descendants. A prescribed bijection transports independent unknown values. Any extra comparable input must fail. Minimize work under an integer deadline D≥7 with unlimited workers, excluding prefix conflicts across simultaneous edits.

**Theorem.** Set L = min(r, 1 + floor((D−4)/3)). Assign the roots levels 0 through L−1 using both extreme levels. For each token traveling from level x to level y charge

    2 − [x > y] + [x = 0 and y = L−1].

Let C be the minimum sum. Then optimal deadline work lies in **[C−r, C+2r]**. The upper endpoint comes with an executable witness. Thus replicating all transfers makes this model exact per copy in the limit. Two levels give TWOPHASE.md's polynomial imbalance calculation. At three levels the cost already encodes Max-Cut. The additive bound does not imply exact polynomial optimization at shorter deadlines.

## Construction

Probe all roots of level i by vacancy put at round 2+3i and delete one round later. A gap numbered j is round 1+3j. Use fresh private children under one first-level and one last-level root, away from all proper endpoints.

* If x>y, move directly in gap x.
* If 0<x≤y, park under a first-level root in gap x and deliver in gap y+1.
* If x=0 and y is below the last level, park under a last-level root in gap zero and deliver in gap y+1.
* From the first to the last level, park under the last in gap zero, transfer to the first in gap one and deliver in gap L.

Sources and destinations in a gap belong to disjoint phases in each region. Private children cannot collide with endpoints or each other. The last round is at most D. As in EIGHT.md, root occupancy excludes stray leaves and presence tests retain all inputs. Removing empty rounds is safe.

## Lower bound

Pick distinct fresh values for the unknowns. Every survivor moves and no helper can be used outside the guarded subtrees, by REALIZE.md. For each region select one uninterrupted root-leaf occupation starting at a and released later. Necessarily 2≤a≤D−2, since two original descendants require some evacuation before root insertion, and two final descendants need a release and a separate restoration round. Selectors may choose different lifetimes independently.

Let A be the earliest and B the latest selected arrival. Give each root raw level floor((a−A)/3). There are at most L distinct levels. If more than one, compress the used levels in order, spreading to both extremes. This preserves all strict inequalities and the two extreme classes. If all levels coincide, no token can travel directly and TWOPHASE.md provides a division costing at most two moves per token.

A one-move token must have source arrival at least three later than destination arrival. It therefore strictly descends in level. For a first-to-last token the source arrives by A+2 and destination no earlier than B−2. If the token uses two moves, parking must start by A+1 and finish no earlier than B. A selected occupation at its parking region cannot end strictly before parking, since release is no earlier than A+1. It cannot start strictly after parking, since arrival is at most B. Ties conflict with an edit at the root. A move requires a vacant destination and cannot overwrite the occupying leaf.

Thus such parking can occur only if the parked token itself supplies the selected occupation. There are at most r such exceptions, each saving at most one. This proves the lower bound even with arbitrary temporary addresses, repeated root visits and arbitrary constants.

## Hardness with just ten rounds

At D=10 and r≥3, replace every undirected graph edge by a token in each direction. The pair costs four within a level or between opposite extremes, three between adjacent levels. Its saving is precisely a cut between the middle and the extremes. Any maximum cut can put a side of size at least two at the extremes and divide that side to use both. See [Garey, Johnson and Stockmeyer](https://doi.org/10.1016/0304-3975(76)90059-1) for the NP-completeness of unweighted Max-Cut.

For m edges make b=3r+1 copies per direction and add two local tokens per vertex, so every region meets the endpoint assumptions. Then C = b(4m−maximum cut)+4r. A cut of size at least K exists exactly when work at most b(4m−K)+6r suffices by round ten. Missing the threshold by one cut edge raises the lower bound above this budget. Consequently exact synthesis under this fixed deadline is NP-hard. The decision problem is in NP by the constructive size cap and named-trie compression of REALIZE.md, which also preserves the independence checks for layers. This reduction also works at eleven and twelve rounds.

## Implementation and checks

tiers.optimize takes a plan and deadline. Beyond two levels this prototype enumerates level assignments, exponential in root count. It returns C, a minimizing assignment and the verified schedule.

Run python3.13 -B -m unittest test_tiers. Independent private-parking timing DP matched all 1,155 three-edge cost tests, including patterns used only to test the combinatorial model. All 1,096 simple graphs on three through five vertices matched exhaustive cuts. On four distinct tokens between two roots, a separate round search abstracting proper slots by region checked 42 instances over 10,768 transitions. These finite controls complement the arbitrary-helper proof.

Using all 425 pinned file names and types at d6036f206787580a4b0f6d8548b43e1579589ecf across six synthetic regions, three transfer patterns were recompiled and replayed with each layer reversed. Entries below are constructed work, each at most 18 edits above optimum.

| pattern | 7 rounds | 10 | 13 | 16 | 19 |
| --- | ---: | ---: | ---: | ---: | ---: |
| cyclic groups | 861 | 649 | 578 | 578 | 577 |
| rank redistribution | 862 | 755 | 718 | 707 | 696 |
| paired regions | 861 | 649 | 649 | 649 | 649 |

These are logical resource bounds, independent of physical execution costs.

Sat Dec 19 21:17:35 UTC 2026 parent 2931ea74e8eefd1a1a771b9550ce2b6d85f3215cedb7855c8fb4201f79272625 new 2aad76c8999c4d6aa8ad217179b2df00a9edba97ad1bc0b69a1ba7422c6f6d5e op 3387. Clean CLI MCP 2bb27f6. Verified 418 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 436 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol tiers_review confirmed vacancy condition. Next eliminate exceptions with local token charging.

Evidence manifest SHA-256 0cdd5d61208cde6db93b55005e38d1a9d79abef5298b810de225feb129565b38.
