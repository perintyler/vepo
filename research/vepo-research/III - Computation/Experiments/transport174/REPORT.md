# Testing priced controllers on native stream bytes

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb, installed clean CLI 2bb27f6 SHA-256 b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6. Use the two-group fixture of twins171, twelve guarded immutable private pins per fresh repository, all IDs in test logs. Read the adaptive tables from price173 with the physical row reindexing of pooled172 (a specialized application of [state aggregation](https://cdn.aaai.org/AAAI/1997/AAAI97-017.pdf)). Each control runs on an independent persistent syntax stream with no access to gate or loss masks. Incidence and IDs are known from controlled construction, each path value or unavailable result must still be acquired during the stationary snapshot.

Two fresh runs each used 120 snapshots including 45 with missing payloads and five repair scenarios plus base withdrawals. Every method matched 5760 destination reports per run including both singleton paths and both orders. Cold rotating checks matched. Each run had 97 setup launches, 250 Vepo launches overall, 3506 stream requests and 26258 requested path positions including controls, with 292 withdrawals restored and byte checked. Each method used eight warm parses and cold controls used 533 overall.

| method | requested positions | calls | request bytes | request + reply bytes | composed all-mask bytes |
|---|---:|---:|---:|---:|---:|
| minimum positions |1545|569|122515|611844|21841741|
| price 1/64 |1545|531|121252|609109|21717028|
| price 1/4 |1546|433|118036|599646|21463375|
| price 1/2 |1553|414|117886|600012|21486429|
| price 1 |1641|352|121697|625390|21993990|
| x all then one per live y |1838|229|130812|678457|23670675|
| packed both + recovery |2910|138|104375|652826|22335488|
| separate full vectors |2880|240|201000|1054831|36253696|

The first four numeric columns are measured or reconstructed from native frames per fixture. Last column is a model over all 4096 pairs with intact payloads. The price 1/4 implementation uses a 10198-byte table and 720 lookups per fixture plus canonicalization and projection. Even charging those bytes once preserves its savings over the full rectangle on these snapshots. That comparison does not price the training search, interpreter, streams, metadata setup, dispatch or output CPU. Wire differs by just 366 bytes from price 1/2. Neither optimality for bytes nor a speed gain follows.

## Framing and failures

Sol noted the same position and call counts can have different costs by path. Querying both paths together initially covers the same coordinates as the separate full vectors but costs 640706 bytes. On a gate failure record that result. A payload failure identifies one class by digest and can hide the other. Query one representative per still-missing live class on each path. This added 30 requested positions in 18 calls and 12120 bytes. Thus accounting by requested positions alone misses an important packing effect.

compose.py replays every sampled action against the full-vector observation for its exact path order. It computes lengths from compact UTF-8 JSON, newline frames, a report list in request order and single-digit parser and pool counts. All reports and frame lengths agreed, including recovery. The second fixture stores actual request and response frames, checked against the paths and pins and parsed responses. Each simulation also regenerated all controllers from those observations. The all-mask calculation composes rows from the fully live and fully dead intact controls for each of the four orders. This assumes position-independent result records and one-digit counters (at most eight distinct contents here). It extrapolates measured framing and is not an exhaustive native run.

Python 3.13.12. In a private adjacent copy with twins171 dependencies use python3.13 -B run.py "$OUT/new1" "$(which vepo)" "$L" "$OUT/payload1.json" and raw.py analogously with new2 and payload2. Save stdout as test1.txt and test2.txt respectively. L is the checked bind61 digest library. Run compose.py 1 and compose.py 2 in the copy with both JSON files and logs beside the script. Each used 126480 simulated controller rounds. No timing. Next derive a byte lower bound and a constructive mixed packing policy.
Evidence manifest SHA-256 e9c11f6ba4a5f2365ebf196aacead98ad03a997db6f17abf6455d4b9da228239.
