# Identical successful walks left opposite endpoints readable

Two checked views of the same exact saved Delta read all 129 directory leaves in opposite order. Each walk acquired 258 Git objects and returned the same exact bytes and executable mode for each file. The fixture verified all 129 directory tree IDs are distinct. Holding only the two endpoint trees then made each view lose the endpoint it had visited last. The two leaf blobs remained present.

| Observer | First endpoint | Last endpoint | Middle control |
|---|---|---|---|
| Forward walk | Leaf returned, 1 successful acquisition | Missing tree, 1 failed attempt | Leaf returned, 1 successful acquisition |
| Reverse walk | Missing tree, 1 failed attempt | Leaf returned, 1 successful acquisition | Leaf returned, 1 successful acquisition |
| Fresh view | Missing tree, 1 failed attempt | Missing tree, 1 failed attempt | Leaf returned, 2 successful acquisitions |

With both trees restored, each warmed view again read both endpoints. Its retained endpoint still cost one leaf acquisition. Two reads of its formerly missing endpoint cost four acquisitions, two for each read. Restoring the tree did not make that endpoint retained. Every error named the exact held tree referenced by that path.

This matched the independently reviewed source, which admits at most 128 distinct descendants per view and separately limits retained tree buffer capacity. The test measured exact returned leaves and Reader-level acquisitions. It did not directly inspect cache membership, measure buffer capacity or exercise a packed repository. Luna independently checked the exact saved test, counts and terminal checksum. The earlier two view tests remain intact. Exact guarded revision `3a2f5a3cdc0ab8059ba497a56c207538a01c665ae699200c4183e4af7a9b2d0d` passed configured workspace formatting, all-target Clippy and all three selected tests, with 319 project tests filtered out. The runner reported a host lockfile difference and used the existing host dependency environment. [Registered control](PLAN.md) · [Exact configured receipt](evidence/CONFIGURED-SHA256)
