# One changed path per revision, with exact per-instance probe cost

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Installed clean 2bb27f6. One stable observation epoch, private revision gates, p required paths. Each row has an independent private class on one path, and otherwise shares a single inherited class per path. All singleton outcomes required. File-specific failure and parse issues are payloads. A vector queries one common path on a set of revisions. This is the incidence-specific continuation of the matching and [probe-commit](https://www.cs.toronto.edu/~bor/Papers/APPROX-RANDOM2022.pdf) comparison in cover118.

## Theorem

Every disabled row needs one probe. Every active row needs its unique private result. Every incident inherited class on active rows needs one more probe. This gives n plus the number of needed inherited classes. Require this exact position count on each instance. Let q be the fewest largest edit groups whose complement has at most q rows. For a nonempty collection the sharp worst-case number of requests is **p+q−1**.

On the all-disabled transcript a vector may include at most one fresh row outside its path's group. Otherwise those two could both be active and duplicate the same shared class, violating exactness. At q−1 requests some row remains untouched because even the q−1 largest groups leave more than q−1 outsiders. Make only this row active. Each of its p classes still needs a request.

Choose q largest groups. Give each outside row its own distinct group as a backup. Probe those group vectors including their backups until the first active response or exhaustion. On first activity pick an active witness. Sweep each path for untested members of its group and known active members still missing their private class. Add one witness for any outstanding shared class. Visit the witness's own edit path last so all potential inherited donors on that path have then been classified. Omit empty queries. If activity first arose on call q, every gate is known and the last discovery path is complete. Otherwise the finish takes at most p calls after at most q−1. Every submitted position pays for one compulsory item. Sol independently proved the same formula. With two rows per group, q=ceil(2p/3). With every group of size at least p, q=p. For n comparable to p, all-active acquisitions fall from np to at most n+p, preserving explicit per-target output size.

## Failed first fixture and revised physical contract

The first twelve guarded replacements of existing tracked Go files did not each create a separate full object named by their final digest. First setup stopped there. On that exact failed fixture, withholding unit0.go's original loose Git blob made all twelve versions unavailable, **including both edited versions**. The error at the edited pin named that original Git object. Three cold vector checks confirmed the baseline, loss and restoration. Whole-source identity alone fails to determine storage dependencies.

For the revised fixture each of twelve independent Git commits has a root omitting just its private path. Add that path under guarded expected full ID and missing-digest checks. Other paths are inherited from Git. Two private variants per path, six paths, 18 distinct sources. Initial native calibration checks ordered mode, path and digest at all 72 cells and restoration repeats it. The client uses the fixed incidence plus current native singleton observations. Gate errors stay on their source revision. Project file-level diagnostics only under identical class labels, with new destination ID and ordered first-failure selection. No generality claim for different storage layouts, edits of existing files or racing requests.

## Results

Two independent completed fixtures, 23 snapshots each, 2208 destination results per policy including singleton and both full orders. Every field agreed with warm native, plus a rotating independent fresh check. Cases include sole active rows, complete outages, malformed syntax, changed and inherited file outages, overlapping loss and restoration. Each stream parsed 18 files. Per run

| policy | positions | calls | max calls |
|---|---:|---:|---:|
| exact tour | 395 | 155 | 9 |
| maximum-first | 466 | 133 | 6 |
| skip disabled | 816 | 133 | 6 |
| full vectors | 1656 | 138 | 6 |

The exact strategy met every position certificate and the nine-request worst-case bound. No total CPU claim. Setup, class indexing, request construction, serialization and output reconstruction remain. This fixture requires reliable context-independent diagnostics for the allowed object faults. Each completed run used 91 directly launched Vepo processes, 768 native requests and 9021 path occurrences. First setup used 61 Vepo launches and the control three more. Every held private fixture file restored.

Python 3.13.12. Run python3.13 -B run.py "$OUT/new" "$(which vepo)" "$L" "$OUT/payload.json" with new private home and bind61 helper L. Repeat independently. For the initial failure run failed.py on a different new home and use control.py on that home with its corresponding setup transcript test1.txt. Test artifacts retain all pins and actual observations. check.py compares completed schedules and verifies 43924 synthetic assignments, including every active set of the physical layout. Next generalize beyond a single private edit and isolate how actual lower-level dependencies differ from final source keys.
Evidence manifest SHA-256 b1ec1ee8126c819f49c703b29014d625d74f553cad01ec0d1e8ddb42194fdc70.
