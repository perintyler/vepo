# Packing the oversized input preserved the observed peer-view behavior

The paired native tests ran the same checked-view fixture with two storage layouts. The control kept the oversized tree loose. The companion stored only that tree in a one-object Git pack without a delta entry. The test verified the pack, removed the disposable loose copy and checked the tree length through Git. In both layouts the 35-byte late directory tree and its executable leaf stayed loose.

| Observation | Oversized input loose | Oversized input packed |
|---|---:|---:|
| Oversized Git tree payload | 4,623,035 bytes | 4,623,035 bytes |
| Capacity for the late tree in the separate diagnostic handle | 4,695,243 bytes | 4,623,035 bytes |
| Capacity of the live shared peer's 95-byte root | 4,623,035 bytes | 4,623,035 bytes |

The packed tree itself decoded into a 4,623,035-byte allocation on a separate diagnostic handle. Both later diagnostic capacities exceeded the 4 MiB retained descendant limit. The matched test still required two failed reads for later admission in the original pool-only case. With a live shared peer, one failed read and restoration sufficed. The original view returned the exact executable leaf during the second late-tree hold only in that lane. Its dropped-peer and separate-handle controls failed on the exact missing tree. All three fresh restorations returned the executable leaf with two object acquisitions. The tests reproduced all 48 behavioral rows after excluding capacity fields from comparison.

Exact revision `008e74edaa2c36216d66aa66a8ea19eb09c9f86d3fa7b52c2ba7850dcf7b2625` passed configured workspace formatting, all-target Clippy and both selected native tests, with 38 direct tests filtered out. The gate and launcher both exited zero. Luna independently verified the single-entry pack construction, exact saved assertions, checksum and logged outcomes. The configured gate reported a host lockfile advisory. The evidence covers an oversized non-delta packed input and later loose-tree holds in the pinned gix implementation. [Plan](PLAN.md) · [Exact saved source receipts](SAVED-SOURCES.json) · [Configured log checksum](evidence/CONFIGURED-SHA256)
