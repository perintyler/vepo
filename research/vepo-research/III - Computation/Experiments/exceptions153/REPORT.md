# Sparse independent edits on a compressed path domain

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Installed clean 2bb27f6 SHA-256 b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6. Six private commits over one binary Git graph of height five. Guard one replacement per row at distinct words 0,31,10,21,7,24 by predecessor full ID and original digest. Each completed setup verifies the saved edited word and its complement. Exact identities retained in test3.txt, test4.txt and the metadata of both payload artifacts.

## A hidden dependency

The first setup saved all edits but had no separate final CAS objects. It could not exercise the promised outages. The second used a clean Go original and six malformed replacements, obtaining six distinct loose objects. It failed the initial dependency model at the first missing child tree. The earlier model expected only the requested word's ancestry. In fact the reader checked the edited word's directory chain first, even on unrelated requests. See crates/vepo-direct/src/namespace.rs lines 55–120 and crates/vepo-project/src/syntax/tests/object_replay.rs lines 300–340 at f1c54b068161b93f8bf353da9f46879e73979e8b019433fc7b2a6a699d0aa044. The [Riker dependency tracking concern](https://www.usenix.org/conference/atc22/presentation/curtsinger) extends here to the errors returned by namespace validation. Neither direct object identity nor content equality captures this context.

For example in epoch 13, row zero of both corrected trials returned a directory-specific error for a/ even at word 31. The same missing object during ordinary traversal can instead produce a Git object ID error. This falsifies the original order model and qualifies Sol's review, which treated the simpler model. The repaired client first probes every edited word and keeps each exact row-level base, root or namespace failure scoped to that row. If the row passes namespace, its edited route is certified readable down to the original blob. A missing original can still be hidden on other paths by an earlier missing tree. A missing final CAS is specific to that edit. All statuses apply only to the current stable observation. No historical data transfer.

## Tight joint bound after repair

For n rows, h≥1 and distinct single edits, count target-path positions with independent required stop reports. Probe the n edited words. If no row passes namespace we are done. Every surviving row witnesses one passing alternative at every tree layer. At most h alternatives remain unknown. Seek a reachable unedited terminal if unobserved. Then probe through greatest remaining reachable unknowns as in frontier149. If fewer than h unknowns remain, at most one more terminal and h−1 gate tests are needed. If all h remain then all live edits coincide, hence there is one live row. In that case the unedited terminal is inaccessible when every other choice fails. If any passes, at most h−1 direct failures and one common record can be visible. When the original blob already failed no separate common success is needed. Thus at most n+h positions suffice.

For necessity fail n−1 private commits. Keep the remaining edited route healthy, make each of its h alternatives absent and require the private CAS result. All n+h stops must be witnessed. On intact inputs with full choice coverage (both choices represented at every layer) the six edit probes and one common witness suffice. The intact lower bound requires independent opaque records at all seven terminals.

## Two complete live runs

Per run 56 stable epochs including simultaneous CAS and namespace faults, private commit losses, shared original absence, all disabled at each layer, worst witnesses, 24 seeded mixed epochs and restoration. All 11424 per-destination results agreed for each client including all 32 singleton names and both full orders. Rotating fresh stream reference also agreed. Each run reached 11 joint positions on six snapshots, seven when intact and six on 25 snapshots. There were 155 exact row-level directory errors across epochs.

| client | positions | calls | sent | received | parses |
|---|---:|---:|---:|---:|---:|
| singleton vectors |10752|1792|797440|2738810|7|
| separate adaptive rows |726|726|79860|245804|7|
| joint adaptive |416|416|45760|136560|7|

Joint and separate selection made 113 and 498 planning passes respectively, with simple scans of rows and levels. No parse count gain against a warm stream. Each joint receipt stores two status planes, direct failure records, row overrides, shared original outcome and private payloads. audit.py reconstructed every result from serialized receipts and the 1741-byte layout. Canonical output 3245874 bytes vs 69990 for the receipts and 154390 for separate source tapes. Per-epoch zlib level 9 totals were 67709 vs 26295 bytes on the first completed fixture and 67757 vs 26288 on the second, excluding tapes and layout. Explicit output expansion remains necessary when requested.

Python 3.13.12. Run python3.13 -B run.py "$OUT/new" "$(which vepo)" "$L" "$OUT/payload3.json" twice with fresh roots, bind61 helper L and distinct outputs, then audit.py payload3.json payload4.json. Each finished run used 96 launches, 3102 requests, 34106 positions including references and 164 verified withdrawals and restorations. The failed first setup used failed.py with the initial unscoped.py client and the second run.py with unscoped.py as client. Preserve both. Next test whether choosing alternate routes before edited words can combine compulsory row probes with common failure collection.
Evidence manifest SHA-256 c293d67aa9d8b0933294c4438a89516c418f2785ceca01f19e6ca2b37f103d78.
