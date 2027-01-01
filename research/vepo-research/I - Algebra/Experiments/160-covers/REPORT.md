# Path partitions inside flat guarded edits

SHORTEST.md and VACANCIES.md solve two flat cases in polynomial time. Mixing required unknowns with exact values makes shortest synthesis NP-complete even when every root is occupied at both ends, every root is a separate file address, and no input is optional. We still allow arbitrarily deep temporary addresses. This differs from the hardness due to directory occupancy in BARRIERS.md.

## A two-way cost correspondence

Take a loopless digraph G on n vertices and m arcs. Use 2n distinct typed constants I(v) and O(v). Construct R = 2n+m incomparable file roots as follows.

| root | input | output |
| --- | --- | --- |
| s(v) | required unknown x(v) | I(v) |
| t(v) | O(v) | x(v) |
| b(u,v) for each arc | I(v) | O(u) |

Use GUARDS.md atomic semantics. Let k be the minimum number of vertex-disjoint directed paths partitioning the vertices, allowing singletons. Then the shortest equivalent script has length **R+k**.

From any partition work backwards along each path. Delete the final t with its exact guard and move its s into it. For the preceding edge u→v move b(u,v) to s(v), then t(u) to b(u,v), then s(u) to t(u). Continue to the beginning and put the starting I at the vacant s. Overwrite each unused b directly. Use the exact initial tests except for the required presence at each s. Each destination of a move has just been vacated. This uses one final write per root and one extra deletion per path.

Conversely, give the unknowns pairwise distinct values fresh for the entire word. Mark the final write to each root. Each root changes on this input so there are R distinct marks. Trace from the first removal or overwrite of the initial file of each t(u). If marked it must deliver O(u) to some b(u,v). That b must have departed earlier. If its first departure was marked it must deliver I(v) to s(v). That s must have departed earlier still. If its first departure was marked it must deliver its unknown to t(v). A put cannot replace a required unknown at t, or make a final write at a root still awaiting a later move.

Retain u→v if all three succeed. Otherwise charge u to the first unmarked departure encountered. These charges are distinct since reached b roots and then reached s roots are distinct, and one operation has at most one departing address. Successful edges have indegree and outdegree at most one. Initial t departure times strictly decrease along each edge, excluding cycles. This partitions all vertices with one path per charged vertex, so any word of length L recovers a partition with at most L−R paths. The argument includes helper paths and arbitrarily many intervening overwrites.

Thus a budget R+1 for a nonempty graph decides directed Hamiltonian path. See [Fernau et al. on path partitions](https://arxiv.org/pdf/2212.11653) for graph context. Membership follows from REALIZE.md. Even parameterizing by the number of edits *above the root count* cannot give polynomial time at fixed parameter unless P=NP. The correspondence preserves additive error exactly in the forward construction and cannot increase it in reverse.

## Implementation and checks

Network.realize accepts a partition and Network.extract accepts a sequence of primitive atoms, checking compilation before extraction. partition tries a maximum matching between out- and in-copies of vertices. When its edges are acyclic this attains the bound n minus matching size. This always works on DAGs. Otherwise subset dynamic programming chooses a permutation minimizing the number of missing consecutive arcs. Breaking at missing arcs yields an optimal partition since any partition can be concatenated with at most that many breaks. This fallback uses O(n² 2^n) transitions with additional tuple copying and targets small graphs.

All 4,165 loopless digraphs on one through four vertices agreed with exhaustive permutations and round trips through primitive words. All 69 through three vertices matched an independently enumerated bound on simultaneous first departures and last arrivals, permitting split survivor moves. Two cases of at most four roots also matched MIXED.md. Run python3.13 -B -m unittest test_covers.

For each of 249 first-parent commits through d6036f206787580a4b0f6d8548b43e1579589ecf, direct edges to later commits sharing a changed path within a window. Use the graphs to generate synthetic transactions.

| window | arcs | roots | paths | optimal edits | saved vs singleton paths |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 150 | 648 | 99 | 747 | 150 |
| 5 | 659 | 1,157 | 47 | 1,204 | 202 |
| 20 | 2,330 | 2,828 | 23 | 2,851 | 226 |
| 249 | 13,145 | 13,643 | 15 | 13,658 | 234 |

All four were certified by matching, recompilation and extraction. The graph is real file overlap. The edit language instance is constructed, with no inference that overlapping commits can be combined or that this changes native runtime.

Sat Dec 19 20:58:04 UTC 2026 parent a75dd0122d727480de9d807860875ae20f7d0a4d46e3befa65c776cd8e3d8f30 new a2d56b5b12d8e2ec7140c42abe1c807bc87cecdc6578cac4f057d95cf956d431 op 3377. Clean CLI MCP 2bb27f6. Verified 403 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 422 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol covers_review gave independent charging proof. Next sharp threshold in forced transfers.

Evidence manifest SHA-256 e30db884226d357b9c8c987806c35a5b03f9c13f332835b5c86e21f356c2488d.
