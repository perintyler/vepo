# Eight rounds suffice for the full executable language

**Theorem.** Every executable nonzero GUARDS.md plan has a parallel implementation of depth at most eight. Without optional input slots, seven suffice. Both constants are sharp. The same construction uses at most three times the fewest possible primitives. For p workers its batched depth is at most 7 + ceil(3W*/p) where W* is minimum serial work.

Assume unbounded fresh components, typed leaf values, atomic success or failure and final tree observation. A round consists of unit put, delete and move edits. Addresses of distinct edits must be pairwise incomparable by component prefix, including equality. Two siblings can be used concurrently. A move's own endpoints can be related since source removal precedes destination testing. These logical rounds assume access to the input plan, fresh addresses and enough workers. They exclude planning, I/O, failure recovery and physical contention. This gives a bounded-depth compiler in the work and parallel-time setting of ROUNDS.md and [Brent](https://maths-people.anu.edu.au/~brent/pd/rpb022.pdf), including a precise domain for every script.

## Construction

Use the image test in REALIZE.md. A survivor is a required unknown appearing in the output. To clear discarded slots, delete with exact or presence guards, or put ANY at optional slots and delete the temporary constant one round later. To probe an empty region put a constant with an absence guard at the root and then delete it. Parking uses distinct immediate children avoiding the first components of every proper input and output below the chosen root.

The hardest case has at least two roots and no root is itself an input or output leaf. Choose roots A and B.

| Round | Independent work |
| --- | --- |
| 1 | Move every survivor to parking under B. Begin all discarded clears. |
| 2 | Delete all optional placeholders. Omit this round if none. |
| 3–4 | Probe every root except B in parallel. |
| 5 | Move every survivor to fresh parking under A. |
| 6–7 | Probe B. |
| 8 | Move all survivors to their destinations and put all final constants. |

If a root is itself an endpoint, choose such an anchor. Move its own survivor, if any, to parking underneath it during initial clearing. After clearing, move all other survivors there. Probe only the roots without a root endpoint. Install every output except an anchor-root output, then that last output after all other parked values have left. This takes at most seven rounds. An anchor already witnessed as a leaf need never be probed separately.

Without survivors simply clear, probe the unwitnessed roots and install constants. For flat constant outputs with flat inputs, use direct guarded replacements and deletes whenever possible. With a single root and survivor, clear the others, route that survivor via the root, then install constants. A fixed point at the root must move to a child and back to check presence.

All phases use pairwise independent addresses across atoms. Every declared input is consumed with its test. Stray comparable inputs cannot be erased and must block a mandatory root occupancy. Fresh parking requires vacancy and cannot interfere with other regions. Thus any within-round ordering implements precisely the requested function. The code checks independence and recompiles.

## Why eight are necessary

Use just two roots. Under each require two distinct unknowns at proper descendants, retained in place. Also discard two optional sibling slots in each. Pick distinct survivor values fresh for the script. Every survivor must remain present throughout. Helpers outside the two regions are excluded by canonical domain equality.

Both roots must hold leaves sometime. When a root is occupied at most one survivor can be in that region. In either an occupancy round or a departure round, the addressed root excludes every other concurrent access underneath it. Hence the region has at most one survivor immediately before and after either type of round. Select one uninterrupted root occupation for each region. They cannot overlap.

* The first occupation cannot begin before round three. Each optional needs an ANY put before it can be removed. Two such placeholders cannot both be cleared by a single move installing the root, and no other descendant edit can share that round. Without optionals, the two survivors already require at least one earlier evacuation round.
* If the first occupation begins in round t it releases no earlier than t+1. Immediately after release at least three survivors are still in the other region. A separate evacuation round is required before the other root can be occupied. The second occupation thus begins no earlier than t+3.
* After the second occupation begins, at least a release round and another round are needed to restore two strict survivors there.

This gives eight, or seven without optionals. The result holds even though the required final writes for surviving values are empty. Direct read-only validation would change the language and evade the lower bound.

## Work bound

Let n and m count input and output slots, h count roots that are neither input nor output leaves, k count survivors and o count optional slots. Set E = n+m+2h. The construction uses at most E+k+o edits. Each survivor costs at most three moves, each optional at most two setup and clear operations before output placement, and only the h roots require extra probes.

In a shortest script let t optional slots install their final constant directly on first touch. Charge E events as in MIXED.md, one input departure per input, one final arrival per output and two endpoints per selected temporary root occupation. For the remaining o−t optional slots count departure after setup, and charge their first ANY put separately. At most two events can share an operation and none share the separate setups. Thus W* ≥ E/2 + o−t. Also k+t ≤ min(n,m) ≤ E/2. Together these give E+k+o ≤ 3W*. The factor approaches three for many distinct survivors going from strict descendants of one root to strict descendants of another. A serial script routes one via the destination root first, the others directly except the last via the source root, costing k+2 for k≥2. The two-parking construction spends 3k+4.

Splitting each layer into batches of size p costs at most seven extra rounds above the ceiling of work divided by p. This gives the stated guarantee even though exact work minimization is NP-hard.

## Evidence and limits

Run python3.13 -B -m unittest test_eight. A relaxed search tracking only selected occupancy phases and the distribution of four survivors, permitting arbitrary redistribution in free gaps, found depths seven and eight over 529 and 554 transitions. Independent address comparisons, reversed layer recompilation and direct execution on optional extremes checked all 6,434 feasible cases among 6,584 small targets. Total work was 44,066 versus 29,592 by MIXED.md. Batches of one, two and five workers met the bound.

At d6036f206787580a4b0f6d8548b43e1579589ecf the initial generic construction used 6,585 edits in 989 rounds for 249 chronological Git jobs containing 1,756 edits. Adding flat guarded dispatch retained the original 1,756 edits in 249 rounds. These input jobs were already independent within each commit. This is a low-benefit control for synthesis. Splitting all 425 tip leaves between two synthetic guarded trees with unknown values retained in place used seven rounds and 1,279 edits. Adding two discarded optionals per region used eight and 1,287. These measure logical concurrency only.

Sat Dec 19 21:09:22 UTC 2026 parent cbf7560b63aa05591734e56c4fbdbca6e4c767ce373af3117455aca6933e32f8 new 54a6550681ef9e96dbd7c6da50a7fb60c4e4242f6e91af17db61ebd2065849b9 op 3385. Clean CLI MCP 2bb27f6. Verified 412 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 431 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol eight_review confirmed extremal family. Next twofold work via oriented groups.

Evidence manifest SHA-256 03aa970d57bf10890a17a48a02e486f5341f0f4c2c9bfabc93c1fa8986c30528.
