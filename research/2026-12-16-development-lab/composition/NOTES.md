# Trial log

## Proposed validation

Build two identical SQLite job queues where a deleted job advanced one queue's ID sequence. Compare prior evidence for a legacy one-byte ID check and a queue contents check. Predict which facts each check needs before running it, then verify those predictions against fresh in-memory replays. Include harmless history, missing observations and a way to break a naive rule. Keep the SQL and checks fixed.

## Observations

- The same SQL and visible jobs yielded IDs 255 and 256. A label edit changed only the display verdict. An unrelated audit row changed neither check.
- SQLite rejected the write on a query-only connection with matching rows and sequence. Included that connection setting in the enqueue comparison. Suppressing the sequence observation also requested a rerun.
- Added a deliberate gap between capture and execution. A transient insert/delete in that gap broke an apparent match. This falsifies using the comparison as a prediction.
- Ran the final script twice. All assertions passed and the two JSON outputs matched byte for byte locally.
