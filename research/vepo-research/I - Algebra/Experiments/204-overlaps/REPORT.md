# What can a valid starting state save?

Two teams A and B own complementary job sets. The joint state is a valid ideal. A sends a deterministic label computed solely from its own projection x. B knows its own projection and this label and must decide the validity of any single B toggle. Recompute labels after accepted changes and deliver updates before further decisions. No concurrent uncoordinated writes are assumed.

## Exact one-way alphabet and change count

Take the distinct completion intervals F(x) of CHUNKS on B. Connect two distinct intervals when they intersect. Equivalently neither one's required set meets the other's forbidden set. The union of their required sets witnesses intersection.

**Theorem.** The least possible label count equals the chromatic number of this graph. A minimum coloring achieves the fewest label changes simultaneously on every legal single-toggle walk.

From a common completion of two different intervals, take a walk inside one to a completion outside the other, swapping roles if necessary. Such a walk exists since an interval of ideals is connected by single-job toggles, by deleting maximal differences and then inserting minimal ones. At the first exit from the other interval, both current states are valid and the proposed toggle has different answers. Thus any labeling separates these senders. Choosing one representative per interval gives a proper coloring.

Conversely a color and current receiver state select a unique containing interval. B can check any replacement of its projection against that interval, including multiple toggles at once. This is an instance of [zero-error side information](https://ieeexplore.ieee.org/document/1055607/) with a local decision task that forces full recovery of the completion interval. If a valid single A toggle changes the interval, the unchanged B projection witnesses intersection. The color must change. Coloring intervals avoids all other changes. This result concerns static labels and counts changes, excluding initial transmission and framing.

On a three-job chain with A owning the endpoints, three intervals need only two labels. The first and last intervals are disjoint and can share a label. The graph class contains induced odd holes. For five independent three-job chains give B their middles. The resulting intervals are all subcubes. Dedicate a coordinate to each nonedge of a five-cycle, pin opposite values on its two endpoints and leave the other three subcubes free there. The five chosen subcubes induce that cycle. The full subcube graph still admits an optimal coloring by the set of free coordinates, matched by all subcubes through one point.

## Evidence

overlaps.profiles enumerates intervals by adding sender jobs topologically and deduplicating. At each step omission excludes the successor cone, and inclusion is available exactly when unblocked. Notice uses certified clique and coloring bounds with saturation-order search on a gap. Distinct intervals and search can be exponential.

Run python3.13 -B -m unittest test_overlaps. Across 1,098 team assignments on forward-edge orders through four jobs, tested 18,436 sender pairs by literal single-toggle conflicts, every adjacent pair for label changes and 16,814 receiver decisions.

At d6036f206787580a4b0f6d8548b43e1579589ecf job i belongs to band floor(i times bands / 249) starting at zero. The teams take even and odd bands. Entries give distinct sender intervals, minimum colors and changes during chronological insertion.

| bands | even team | odd team |
| ---: | ---: | ---: |
| 2 | 7 / 7 / 3 | 7 / 7 / 3 |
| 3 | 12 / 10 / 5 | 12 / 12 / 6 |
| 4 | 27 / 16 / 11 | 25 / 16 / 9 |
| 5 | 37 / 18 / 17 | 39 / 25 / 10 |
| 6 | 24 / 12 / 12 | 27 / 11 / 12 |
| 8 | 48 / 16 / 15 | 41 / 16 / 20 |

At eight bands the two directions together use 140 fixed-width payload bits for 35 updates instead of 210 for full intervals. All sampled 3,000 toggle answers matched direct validity. No change-count saving is possible in this model.

The first run exhausted the six-band search. Its per-direction counter allowed 344,471 aggregate expanded nodes against the intended 250,000 run budget. Recorded that overrun and enforced a shared limit. Trying a greedy clique from every seed then gave matching explicit cliques and proper colorings in all twelve cases with zero branch expansions. Whether a full graph can require more colors than its largest clique remains open here.

Sat Dec 19 23:42:33 UTC 2026 parent 662a1ad1f70a3310ab8d4be0c97eff3f4b44e00c29b992f7f5e388bcc9d0d4f8 new f417e819b5369eb06256fa74f2e0f0c2daa8c78c56e15bc32759f072cdbde069 op 3458. Clean CLI MCP 2bb27f6. Verified 535 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 553 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol overlaps_review showed an induced hole. The first panel exceeded its aggregate color budget. Corrected per run and replayed with zero branch calls. Next test composability under the valid-state promise.

Evidence manifest SHA-256 80eaac0d953f4d551e9d456f6ab75b9640dd72bbbd4b95a8706f1e05389a6923.
