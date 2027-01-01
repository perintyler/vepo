# Native ancestry at eleven inputs

The native shortest-distance scorer first chose U at eleven occurrences. Independently enumerating all 360 multiplicity vectors of total arity 2 through 11 over the fixed three-tip graph found one winning vector, (7,3,1). The native result matched a separate complete Floyd–Warshall distance oracle for every vector. Reversing the winning order retained U. Removing one occurrence from each of the three tip positions yielded V1, V2 and V3 respectively. The planner chose V1 on the repeated-tip input because its maximal-tip preparation retains each distinct tip once.

The preregistered continuation created eleven distinct, incomparable aliases. They referenced the old tips seven, three and one times respectively. Each old common candidate gained eleven in summed distance. The native shortest-distance scorer and planner both chose U for those eleven distinct aliases.

A blind Sol reviewer independently recovered the comparison margins and the unique first vector before execution. The test uses the real Vepo SQLite ancestry loader and score and planner-base entry points. It uses synthetic IDs and graphs, including a complete oracle that accounts for shared vertices even in the single-distinct-tip case. Results apply to this graph and these bounded queries. Production merge, real content-address ordering and general arity are outside the fixture.

| Run | Exact Delta | Scope |
|---|---|---|
| Original RentAMac | `83d1d67e2a800d322599dcf62b1c8d2088dcb8469fbffbab64b8f0d214f79ad2` | Rust 1.100.1, one test passed and 50 filtered |
| Alias continuation RentAMac | `272061e5526dd809a74fb28235daaf5fe51d49366f5c8d8e1cc919c9bd554b04` | Rust 1.100.1, one test passed and 50 filtered |
| Alias continuation local configured | `272061e5526dd809a74fb28235daaf5fe51d49366f5c8d8e1cc919c9bd554b04` | Workspace formatting, core all-target Clippy, one selected Rust test passed |

Archive SHA-256 values were `59ec6c1b2098f7da841b286849f6cf65b2453f737508aea3822b66a59a546b0b` and `270a404de34da44d60c09a083fb3921ff61e4c85014ccf8b1fcad6d322521dd4` in dispatch order. The respective 269-file source manifests hashed to `2b9768ca8cf0a9207024dcaa75a2a7e83b054436744ca7f20707a9cfd03c54c8` and `689cb7b3bdfc264831d35510fee9cc07d257c3dc377d63cae3de1eb3c8dfe6d2`. Both private remote directories had 436 MiB at cleanup and their absence was verified over pinned SSH at 09:59:45 and 10:02:19 UTC respectively. The receipt hashes are in [original evidence](evidence/SHA256SUMS), [alias evidence](evidence/ALIAS-SHA256) and [local evidence](evidence/LOCAL-SHA256).

The independent post-run review verified all six Mac receipt entries against their manifests and matched both exit statuses, pinned revisions, toolchain and native output with the configured local replay. The logs print the aggregate and winners. The saved assertion code holds the full per-vector comparisons and full-scorer alias check.
