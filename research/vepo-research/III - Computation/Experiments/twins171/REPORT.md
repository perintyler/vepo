# A six-request adaptive branch on twelve private Vepo revisions

Reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb, CLI clean 2bb27f6 SHA-256 b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6. Run logs record all guarded private test IDs. Same local product setting as rare170. Compared with the [many-arm scheduling analogy](https://arxiv.org/abs/2107.11911) this implements an exceptional synchronized branch with exact ordered error reconstruction. No novelty or elapsed speed claim.

## All 4096 mask pairs

Two independent copies of front167 share left.go and right.go and have eight disjoint payloads and twelve distinct gate commits. The controller sees only tested gates and exact class evidence on live gates. Inputs stay stable during one snapshot. fixed uses the optimal xyyxxy and the initial actions of rare170. switch adds its adaptive branch. split uses the single-group trigger and separate requests per group with twice the cap. The certificate sum is 54272.

| policy | positions | nonempty calls | table lookups | worst excess |
|---|---:|---:|---:|---:|
| fixed |54528|20256|40960|2|
| switch |54512|20455|38400|2|
| split |54400|38528|40960|2|

Every method takes 49152 group steps here. Of 512 triggers only 16 pairs save a position, with focal mask 27 and the two specified donor gates live. All other pairs tie. This sharpens the distributional caveat in rare170. Its suggestion of possible individual losses should not be applied to these actual tie choices, which weakly dominate on positions. The additional 199 calls would reverse the comparison with fixed at a price above 16/199 positions per call ignoring all other costs. These policies do not optimize calls. Sol recommended minimizing pooled calls over all position-optimal actions with joint feedback. This is the next test.

Compilation starts with 129 fixed table entries and grows to 175, serialized together in 3874 bytes. The extra search includes 96997 adaptive branch expansions and 47782 controls (compiler.txt). The time to amortize this work is unknown. The static incidence map is certified by construction and charged in fixture setup. No discovery of arbitrary revisions is assumed.

## Native verification

Two fresh private repositories, each with 162 snapshots including trigger marginals, controls and 50 withdrawal/repair scenarios. Sampling deliberately overrepresents improvements. Per fixture every method matched all 7776 singleton and ordered destination reports including competing unavailable payloads and missing base failures. A rotating fresh request also matched in every snapshot. Exactly 324 object moves out and 324 restorations with final byte checks. Each method used eight warm parses. Cold controls used 801 total. Each fixture required 97 setup launches and 288 Vepo launches overall, 4157 stream requests, 24924 requested positions including controls.

| method | positions | calls | calls spanning both groups | request and reply bytes |
|---|---:|---:|---:|---:|
| full single-path vectors |3888|324|324|1426018|
| fixed |2182|759|414|861716|
| switch |2144|777|431|851151|
| split |2142|1487|0|925943|

Offline certificate sum for those cases is 2139 per fixture. Of 38 fixed-to-switch positions saved, 18 are on the first 112 cases, 18 under payload loss and 2 on subsequent intact cases. The raw cross-repository equality check failed because independently created Deltas have different IDs. pins.py checks the bijection against logged row and commit identities, relabels only delta_id fields for that comparison, and verifies everything else equal. Within-repository equality always used the original full IDs.

Python 3.13.12. In a private adjacent copy with the same reader62, bind61 and names86 dependencies as front167 run python3.13 -B compiler.py and offline.py separately. Run python3.13 -B run.py "$OUT/new" "$(which vepo)" "$L" "$OUT/payload1.json" saving stdout in test1.txt beside the code. Repeat with another fresh root, payload2.json and test2.txt. L is the bind61 digest library checked by run.py. Run pins.py with those two JSON paths. audit.py is the preserved failed first comparison. No Cargo run or timed test.
Evidence manifest SHA-256 e0d8f38b6c6f9ffd62495113a49f377f632b1749f3559bbe4464fe9b31582215.
