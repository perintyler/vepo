# Equal Go file receipts can depend on different fresh storage

The disposable fixture held either the original Git leaf of `case.go` or one real packed block row of a private draft with byte-identical text and equal executable mode. A third, untouched draft also read through the saved Git leaf. The exact draft descriptors and current tokens stayed in place. Every available source returned the same file diagnostic. Each row retained its own saved or draft identity.

| Stable holds | Saved | Untouched draft | Owned draft |
|---|---|---|---|
| Neither | Clean | Clean | Clean |
| Git leaf only | Missing Git object | Missing Git object | Clean |
| Packed block only | Clean | Clean | SQLite unavailable |
| Both | Missing Git object | Missing Git object | SQLite unavailable |
| Both restored | Clean | Clean | Clean |

The test used normal guarded draft creation and editing. Its healthy draft materialized to the declared Go text, and its frozen view consisted of multiple extents. It selected a single row from the actual draft block store, checked the current revision and exact row mutation count, then restored that row's original key and bytes. The owned draft reported `store error: SQLite error: Query returned no rows` when the row was absent. Its returned draft packet identified the request. The text did not expose the specific block. The saved error named the missing Git object in both the saved and untouched rows.

All seven phase reports, including intermediate and final restoration, matched their cold-batch and isolated-row references. The warm session parsed once at baseline and zero times afterward. The separate cold batch parsed once whenever any provider group could supply the text, and zero times when both were held. In the packed-block-only loss, the saved Git bytes remained readable and the owned draft still failed its own read. In the Git-only loss, the owned copy remained available. This gives a four-state presence table for the two provider kinds even though every successful file diagnostic was identical.

Exact test-only Delta `a691515aebd64455c94698f29030b69fe9dab0c204efe5bbb80424f4b26dbf11` passed configured formatting, all-target Clippy and all 41 selected syntax tests, five CLI and 36 project tests. The project selected set includes the two earlier mixed-stage and lifecycle controls and the new packed-source fixture. The separately saved earlier slices remain verified. [Registered intervention](PLAN.md) · [Configured receipt](evidence/CONFIGURED-SHA256)

An independent Luna verified the configured checksum, all seven emitted phases and the saved report comparison assertions. The five non-project tests ran in the CLI draft integration binary. The untouched request carries its current draft identity even though it reads the saved source.
