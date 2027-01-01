# Exact constants for two-path observations

Reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. This is the path-partitioned case of choice165, related to [priority matching](https://www.abari.ca/files/pdfs/BPS_TCS_2019.pdf). Distinguish the acquisition graph from the row-to-class assignment graph. Here each revision is an edge joining its left and right class, with a private unknown activation. One first visit can pay for its gate and one class. Equal classes have matching path, mode, digest, language, report scope and recipe and a shared failure dependency.

## Bounds

Two paths still permit a loss of floor(n/6) under optimal deterministic scheduling. On a square double two opposite edges. For any first edge xy selecting x, make active that edge plus all edges avoiding y. These remaining three edges form a doubled pair with a leaf. They can cover three classes, and the seed could have covered y. No later first visit can now cover y. The initial activations can be fixed for each deterministic policy. Disjoint copies, padding and choice165 give sharpness.

If no pair repeats, the sharp bound is floor(n/8), ratio 9/8. In fact the upper bound holds for all simple triangle-free residual graphs. Use the choice165 expansion with a seed xy selecting x for which any connected cyclic set containing x but excluding y touches at least eight edges. Every loss then consumes a disjoint block of at least eight positions.

To find such a seed ignore isolates and use any leaf first. With minimum degree three, a violating set must have at least four vertices. Five or more already touch at least eight edges by the degree sum. Four form an induced square with at least four boundary edges. Otherwise take x of degree two and try either neighbor y. A violation must contain x as a leaf and at least four cycle edges, leaving at most six internal edges and at least one boundary. With six internal edges the only boundary is at x. Removing x leaves a connected triangle-free graph with five edges and a cycle, hence a single cycle with possibly one attached edge. Deleting the cycle vertex toward x isolates the other cycle vertices from all outside vertices and leaves them acyclic. Select its cycle neighbor on their joining edge.

With five internal edges there is a square Q plus leaf x. The square touches at most six edges since xy is disjoint. It has at least one exterior edge. Choose a vertex z on Q with no exterior edges next to a vertex u with one or more. Select z on zu. Write the square z,u,w,v. Any violation must contain v. It touches both zu and either vw (if w absent) or wu (if w present) as boundary edges. Only five internal edges remain, forcing a square through v plus leaf z. With w absent v would need two exterior edges. With w present v and w each need one exterior edge. Neither is possible since u already uses one of at most two. Sol gives a separate case proof for bipartite graphs in CHALLENGE.md.

For the lower bound use K3,3 with one edge missing. After deleting either endpoint of any edge the rest is connected and cyclic on five vertices. Activate a spanning unicyclic subgraph there plus the first edge, with the deleted endpoint the unchosen one. Offline can cover all six vertices in first visits. At least one extra is forced. audit.py checks all 4095 nonempty subgraphs of labeled K3,4 for the seed lemma and the first-edge trap. The smallest traps had eight edges. This is an independent obstruction check, not enumeration of every adaptive decision tree.

## Vepo result

Installed 2bb27f6. Six independent loose Git commits and 12 guarded file additions. Two fresh private repositories, two paths and four shared Go payloads including syntax errors. All 64 activity masks and 36 further combinations with shared class withdrawals and restorations. Every method matched all 2400 destinations in singleton vectors and both path orders, plus a rotating cold control per snapshot. Exact parser diagnostic, pin, file mode and unavailable reports as in grid119. The batched expansion submits every edge touching the current taken set, grouped by requested path. Duplicates in a wave cannot discover another free endpoint, so this preserves the block bound.

| policy | positions | calls | total syntax bytes |
|---|---:|---:|---:|
| native vectors |1200|200|449352|
| balanced first visits |682|276|272701|
| static matching |674|472|292056|
| sequential expansion |641|639|298042|
| batched expansion |641|503|283229|

Offline minimum 640. Both expansion policies lost only on mask 57, seven vs six. Aggregate 641 is optimal on the test list since every possible first move loses on at least one of the included masks. Four warm parses for all, 232 rotating cold parses. The lower probe count costs more calls than vectors and more wire than balanced. No timing claim. Each fixture made 167 launches, 2590 requests and 8338 submitted positions including controls, and restored 114 objects with byte checks.

Python 3.13.12. Run python3.13 -B run.py "$OUT/new" "$(which vepo)" "$L" "$OUT/payload1.json" with bind61 helper L. Repeat with fresh paths for payload2, then python3.13 -B audit.py payload1.json payload2.json. Log files include all generated pins and bases. Next solve the request versus first-visit matching tradeoff exactly on these snapshots.
Evidence manifest SHA-256 ed2c7125332d9eec2c8d40238f9258d73254ed24b9a3b92878e4e8390638fc83.
