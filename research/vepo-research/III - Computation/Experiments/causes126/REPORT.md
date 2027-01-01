# Reconstructing current verdicts from learned causes under overlapping edits

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Clean 2bb27f6 SHA-256 b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6. In contrast to opaque whole-file outcomes in overlap125, here storage causes have a known priority form. This combines the [Riker](https://www.usenix.org/conference/atc22/presentation/curtsinger) dependency concern with the first-missing training of peel108 and the homogeneous121 acquisition bound. The contribution is a sufficient criterion for the same acquisition bound even for heterogeneous reports.

## Model

At a fixed revision and path the observed report is determined by the first absent object in an ordered chain, else a fixed healthy record that can contain syntax diagnostics. Chain order is revision commit, common root, original Git file by path, optional private loose payload. Other state immutable, current availability entirely unknown, all absence patterns allowed. Object-specific failure records identify causes uniquely after removing the target envelope. Aggregate in order and stop at the first missing object, suppressing any earlier syntax issues. A report read costs one position per requested revision and path. No direct store inspections at prediction time. An epoch must be stable. Fault injection only in disposable fixtures.

Training removes all four layers then successively restores the earliest remaining layer. Query all singletons at each level. Record complete failure messages, check shared identities, learn the optional dependency by the named failure and retain healthy records. Sol showed four traces suffice conditional on active gates and reliable names. Unnamed private choices among m candidates or none require ceil(log2(m+1)) binary traces in the worst case with indistinguishable failure messages, by assigning distinct nonzero absence codes. Separate single-layer removals cannot test priority. Here combined removals exercise adjacent priorities throughout. Still assume the ordered chain model and output composition, with held-out native combinations testing both.

## Conditional theorem

Suppose the cells with optional private payloads form a matching of rows to paths. Write a for active commits. The minimum positions per snapshot are n if a=0 or root unavailable, otherwise n+max(0,p−a). Each gate must be tested since changing it affects its row's observable response. With an active row and present root each path needs an active witness since toggling the original file changes that response. A gate observation can jointly witness only one path.

Test each matched row on its matched path first unless the shared root has failed. A positive gate reveals the root and, if present, that path's cause and any necessary private outcome. A failed gate eliminates the only possible private requirement on that path. Use each remaining fresh row on a still unwitnessed path until none remain or all rows are tested. Batch all remaining fresh rows together on the last missing path, if reached. If necessary finish residual paths with one known active row. When root failure is known, finish all gates in one call. Every fresh active row before path saturation earns one distinct witness. This meets the bound, including hiding a private result behind a failed original. At p≥2 the all-failed-leaves subfamily forces singleton fresh probes before the first success in an exact policy. Two successes in one vector could be the sole two active rows and waste a path witness. Making the last row the sole active then forces n+p−1 calls, attained by this strategy. No claims for direct filesystem observations or unmodeled edits.

## Evidence

Two fresh fixtures for calibration, the second also tested end to end. Eighteen guarded edits, twelve commits sharing one tree of six Go sources. Three private dependencies identified at row/path indices (0,1), (9,3), (4,5), with a distinct failure for each. Sixty-nine other cells healthy with the three payloads missing. Forty-eight test snapshots including each single loss of a shared or private object, compound losses, sparse and dense gates, restoration and fourteen seeded combinations. Every model, adaptive removal and full vector output matched all 4608 native destination reports per policy, plus one rotating cold control per snapshot. Every certificate met. In the all-active healthy case six calls used twelve probes against 24 adaptive and 72 full. With no active rows twelve calls used twelve probes against four and twelve adaptive.

| policy | positions | requests | max requests | parses |
|---|---:|---:|---:|---:|
| learned causes | 640 | 436 | 17 | 24 |
| opaque adaptive | 1013 | 309 | 9 | 24 |
| full vectors | 3456 | 288 | 6 | 24 |

Training adds 360 positions, 30 calls, 24 parses and 22 withdrawals and restorations. Thus even leaving aside interventions and fitting, the 1000 positions save only 13 over opaque adaptive in this suite while spending 157 extra calls. Training used a separate stream. No net speed claim. Warm native also parsed only 24 files. Calibration and restoration must be included before adoption. Per-fixture training masks are intrusive. A production substitute would need proven storage semantics or other safe evidence.

Python 3.13.12. Run python3.13 -B calibrate.py "$OUT/new" "$(which vepo)" "$L" "$OUT/payload1.json" for the calibration-only run. Repeat with run.py and fresh paths for payload2.json. L is the bind61 helper. First fixture 80 direct Vepo launches, 30 requests, 360 positions. Second 133 launches, 1501 requests, 17205 positions. All held objects restored byte for byte. Exact pins, branch transcripts and predictions retained. Next characterize the obstruction when sensitive cells share paths or rows and replace exhaustive training.
Evidence manifest SHA-256 46742b8416c106514a1d5270c8afa50c30733feea2d22d6e4efbc67f6480baea.
