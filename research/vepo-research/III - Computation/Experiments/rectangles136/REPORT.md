# Live rectangular acquisition with private and shared failures

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Clean 2bb27f6 SHA-256 b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6. Six independent commit gates, one tree, four original Go files, 24 guarded syntax-fallback replacements as in dense129. No historical availability training. Model each recipient's gate, root, mandatory Git leaf and private replacement in that priority order in one stable epoch. Recognize exact diagnostic and object identity. All other recipient results require their own acquisitions. Compared with [cascade feedback](https://bkveton.com/docs/nips2015a.pdf) the real protocol answers separately at each row of a rectangle. A failed row supplies no preceding file records. Other rows may succeed in full.

## Schedules

Full, gate skipping and column scouts use one path per vector. Rectangle retry starts with every cell. Remove each recipient's observed failure or returned files and regroup rows by equal outstanding sets. Leader starts with one row on all paths. On gate failure move to the next row. Within a live row repeat on still-needed paths until every singleton outcome is known. Each observed shared loss then serves others after their gate is confirmed. Request remaining paths on other rows together, and regroup only affected rows for recovery. An outstanding gate alone is probed on one path even if all files share known losses. Gate first starts with the first path on every row then uses the leader rule. All policies rebuild ordered reports with target IDs, private errors, parse diagnostics and first unavailable statuses.

Sol correctly flagged that a private scout error cannot be copied to the rest of the column. The proposed 43-position lower bound for a single private failure in the later 20-cell gather assumes one failure suppresses every row. The native interface preserves each unaffected row. At snapshot 36 a private failure on the first path of a nonleader cost 27 positions including the first four leader cells. The retry was just the three unreported cells of that recipient. This refutes applying the whole-rectangle failure assumption to private losses.

## Measurements per run

Two fixtures, identical schedules. Each client matched all 1800 destination results in 50 epochs, all singletons plus two complete orders. Every epoch included one rotating independent cold-stream control. Both orders of recipients for overlapping private and original failures, root loss, sparse activity, no gates, all private outages and restoration. All 113 withdrawals reversed with byte equality. Each client observed all 35 unmasked private failures.

| strategy | positions | logical attempts | calls | request bytes | reply bytes |
|---|---:|---:|---:|---:|---:|
| full vectors |1200|1200|200|87200|379088|
| skip |1008|1008|194|74132|321998|
| column scouts |810|810|266|63314|268988|
| rectangle retries |1902|1209|112|46157|258996|
| leader |1110|813|192|36385|201276|
| gate first |900|834|176|45620|231243|

These count compact request and actual reply text in UTF-8 including newlines, excluding final destination serialization. Logical attempts count path prefixes through failure, charging one on gate or root failure. No direct filesystem count. Every warm strategy parsed 24 files. Gate first beat gate skipping in all five columns but no policy dominated every rival.

On the sixteen all-active Git leaf masks, leader spent 301 positions in 63 calls vs 816 in 47 by retries, 384 in 64 full, and 264 in 88 by column scouts. Exactly n(p−r)+r+B(p,r) leader positions as in slabs135, plus five gate probes on the all-lost case. On the healthy snapshot a single rectangle wins. On the all-private failure snapshot leader used 60 positions and eight calls vs 24 and four full. At sole last-row activity with every original absent it used 30 positions in nine calls versus nine in four with column scouts. Output and cost measurements include these reversals. No speed claim.

Python 3.13.12. Run python3.13 -B run.py "$OUT/new" "$(which vepo)" "$L" "$OUT/payload1.json" twice with independent new roots and distinct outputs, using bind61 helper L. Then python3.13 -B check.py payload1.json payload2.json. Per run 143 direct launches, 1494 requests and 11142 target-path occurrences including setup and checks. Exact synthetic IDs and all reports retained. Next characterize how the true per-row failure protocol fragments retries, and whether common query ordering can bound it.
Evidence manifest SHA-256 cfc6fb253c3564602277d3d32ea3776a50525ad13a9487aae5838e5ba0bb9859.
