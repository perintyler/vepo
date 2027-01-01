# Planning and auditing feedback rounds

The research API in research/foundations/batches.py plans whole batches of schedule checks and recovers a swap route under the F261 hidden alternating chain promise. An optional audit independently verifies connectivity under weaker prefix-rule assumptions. The caller supplies a batch checker. The code never runs a repository workload. This is a bounded implementation of F261–263 in the [limited-round learning](https://proceedings.mlr.press/v65/agarwal17c.html) setting, with verification using F247 and F257.

## Work and width

Each group has n=1…8 actions. At a stage with h unknown in each group, the planner considers resolving t=1…h positions at both ends. A relative rank k has B(h,k) possible prefix sets. In fast mode query depths t,t−2,… from both ends or all odd ranks to finish. Two consecutive unknown positions between known prefix sets are recovered by alternating group membership. A terminal pair needs no query. In audit mode query every depth through t. Test duplicated ranks only once. Both choices leave the same problem with h−t per group, switching starting group for odd t.

Discard any choice exceeding the width limit and minimize current work plus the optimal residual with one fewer batch. The residual depends on sizes alone by relabeling, so this is exact within the specified symmetric family. Reject excess total work before any checker call. Query costs are capped at 15000, and the planner makes no universal optimality claim. A valid transcript needs exactly one hit on every queried layer and nested hits with the right action counts. A completed decoded word reproduces the transcript since no candidates elsewhere in those layers are valid prefixes.

## Why audit

With A=(a,b), B=(c,d), word acbd, add a hidden requirement that b and c are on opposite sides. This is a pair of ternary checkpoint rules. Rank two fails, and the endpoints are disconnected. The fast one-batch protocol sees identical hits and misses at ranks one and three. Sol audit264 identified this lock. At n=1 fast mode can skip even the sole interior rank, giving an even smaller instance when that optimization applies.

Audit mode retains one actual passing history per interior rank. F247 then lifts successive nested assignments differing by one bit to a path in the strongest compatible model of F257. Any genuine prefix checker obeying that model's assumptions accepts this route. The initial and target orders must actually pass. There are at most 120 pairs, two gaps and at least two observed configurations per pair per gap from the supplied endpoints and exterior states, so at most 480 generated rules fit the compiler. A non-chain checker may be rejected despite a legal route. This is a sufficient protocol for that wider class.

## Validation

Guarded three-path edit from 872f951abc3f1d0ab7742670e76f8fe4dd143e23585f670355db71291bad4e38 to 619b4c9b016a58ef3178e3ad4b772585b9538b9fd22da899f97c273e2e8a903a, base d6036f206787580a4b0f6d8548b43e1579589ecf. Saved bytes and modes verified, Slot 27 sync lifted zero. Configured vepo check with the three changed paths ran cargo fmt only. Native syntax clean on 106 Python paths. Python 3.13 -B -m unittest discover -s research/foundations -v passed 250 tests including six new tests. The first documentation example was rejected before the audit callback because its proposed budget undercounted even layers. The preserved draft and corrected 14-check audit illustrate the preflight guard. Corrected example passed. No Rust tests selected by this change.

From Slot root run Python 3.13 -B -P on the absolute offline.py path with PYTHONPATH set to absolute research/foundations. This checks 1144 planner choices against 510 depth compositions. It verifies 4893 discoveries using 218691 oracle probes and checks each route by explicit cut membership after every swap. All alternating words through n=4 and a reversed word in each larger size were included for every feasible tested round count and mode at default caps. At n=8 fast work falls from 11440 in one batch to 674 in two and 70 in seven. Audit in one batch exceeds the cap. It takes 1052 in two and 71 in eight. No elapsed-time or real team speedup inference. Pre-reserved and used 225238 structural units. Model inference costs unknown. EVIDENCE.sha256 digest f1ac9c4f24af096c74e5a6e5ef1aed45fb06931489849416c0bfff25f47b1e43.

Next distinguish the cost of discovery from paying for one final round to fill any gaps in the positive certificate. How much can a checker save by identifying a violated relation?
