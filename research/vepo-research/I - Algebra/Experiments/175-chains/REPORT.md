# Retain more freedom for the same message

Use PROGRESS.md and MAKESPAN.md. Count unordered pairs q among the n marked first-touch jobs. Flexibility measured by unordered pairs and chaining a fixed schedule are established ideas in [partial-order scheduling](https://openresearch-repository.anu.edu.au/bitstreams/ea0fc7be-1ee8-44ba-9362-cd49d5aa5018/download). Here the constraint is the price of exact static recovery, and only the marked order enters this objective.

**Sharp bound.** Given B tags, q ≤ B−1−n. Each ideal is determined by its maximal antichain. The empty set, singletons and incomparable pairs already need 1+n+q tags. Equality in this count holds exactly at width at most two. In particular even perfect coding cannot keep 36 independent marked pairs with 92 marks and seven bits.

## Find an interval of sharp points

Fix a feasible timing of all jobs with at most two marked jobs at any time. Sort marks by time. Project the original transitive order, including dependencies through unmarked jobs. Add only strictly time-increasing marked arcs. These lift without extra marked consequences, since portions of any implied path through unmarked jobs already belong to the projected order.

By Dilworth's theorem any width-two or narrower extension partitions into two chains, allowing an empty chain. Keep just the original order and consecutive same-chain edges. This can only increase q and preserves the width bound. Conversely any two-coloring with different colors at ties gives such an extension by linking each color in time order.

Process one mark x at a time. Store the complement in the processed prefix of each chain tip's inclusive downset, with empty downset for a missing tip. To append x to chain A, start from its complement S. It consists entirely of elements of B, in a suffix. The tip already forces everything outside S. Of the original incoming neighbors of x in S take the last. Remove it and all earlier elements from S, since they are a chain. No later member of S can precede x in this closure. If there is no such neighbor keep S. The remaining size is the exact increment to q, and this remaining suffix becomes A's new complement. Add x to B's complement. A tie requires the preceding mark in A's old complement. Chain names are irrelevant, so put the complement containing x second. Retain a highest score and a witness for each state. Future gains depend only on these complements. The state count may be exponential.

From any resulting order insert still absent strict-time comparisons by **decreasing index distance**. Every transitive consequence of a single insertion other than itself has greater distance and already holds. Each insertion therefore costs one unordered pair and saves one tag. Stop anywhere down to the number of tied pairs. The resulting interval consists entirely of globally sharp points even if the starting witness came from a pruned search or just one timing.

## Checks

Run python3.13 -B -m unittest test_chains. On 1,220 inputs (all allowed forward edge subsets with all untied or doubly tied ordered layers through four marks, plus five strictly ordered times), enumerated extensions independently. Checked all 4,966 returned points including literal ideal counts. A hard transition cap raises OverflowError. Optional beam pruning sets exact=False if it discards any states.

At d6036f206787580a4b0f6d8548b43e1579589ecf use the 164-round Git witness from MAKESPAN. Full search exceeded 100,000 transitions. A beam retaining 128 states per step found q=257 in 11,524 transitions. No assertion this is the maximum at width two. The interpolation proves **every** tag budget from 100 through 350 is sharp under the original deadline. Below 100 is impossible by MAKESPAN.

| tags | bits | marked unordered | all unordered |
| ---: | ---: | ---: | ---: |
| 100 | 7 | 7 | 1,257 |
| 128 | 7 | 35 | 1,394 |
| 256 | 8 | 163 | 1,915 |
| 350 | 9 | 257 | 2,140 |
| 6,832 original | 13 | 526 | 2,805 |

Rebuilt the full order at each of the four new points, checked exact tags, whole function and ten seeded lifted recoveries each. All-pair figures are achieved counts only. Seven bits allow five times as many independent marked pairs as the minimum-tag solution. Eight bits allow 163, the exact optimum. No claims about latency or the cost of installing dependencies.

Sat Dec 19 21:57:39 UTC 2026 parent 0e13b6bb530c29533de1af5ca56221ff298d15ab7933f509c98ed15897507ac8 new 4878c3bfddd7f644c53d5dad3d4b672b11bddad3bc07b0312bb35749e6a9c896 op 3404. Clean CLI MCP 2bb27f6. Verified 448 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 466 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol chains_review validated transitions and interpolation. Oracle inputs comprise 1220 cases with 107230 inner order-containment comparisons. For the Git timing retain the adjacent 174-makespan/panel.txt or regenerate it from 174. Next examine algebraic cost of merging tags for read-only introductions.

Evidence manifest SHA-256 484e7a54f9129814cdf8629a00340afd6474c40e976c8e2892286aee32712d5a.
