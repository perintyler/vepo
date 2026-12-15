# Slot research

study, 97,376 files, Linux-7.2.12-orbstack-00394-gbecdd6130068-aarch64-with-glibc2.39. Fixture preparation took 36226 ms. Reused fixture = False.

All times are milliseconds. Total runs through the traversal. Git runs afterwards.

| Method | n | Open | First read | Compile + run | Traverse | Total | First Git | Disk MB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| sparse | 3 | 1209.89 | 0.82 | 160.92 | 162.35 | 1537.85 | 18.21 | 0.00 |
| native | 3 | 13337.79 | 0.65 | 164.77 | 422.08 | 13854.73 | 81.06 | 104.46 |
| lazy | 3 | 356.33 | 0.80 | 164.24 | 395.68 | 917.10 | 648.35 | 0.00 |
| snapshot | 3 | 9813.01 | 0.61 | 201.80 | 330.89 | 11066.83 | 99.68 | -16.71 |
| snapshot+roll | 3 | 5275.03 | 0.43 | 444.81 | 243.76 | 5676.47 | 100.66 | 0.38 |
| idle+roll | 3 | 1420.35 | 0.57 | 329.04 | 171.50 | 1873.57 | 31.14 | 0.00 |
| plain | 3 | 0.02 | 0.12 | 168.80 | 329.68 | 498.66 | 243.38 | 0.00 |

Nested diagnostic timings can overlap.

- native — lease 13336.01, projection 11916.69, skeleton 11907.53, watcher 665.60
- lazy — index_init 583.84, lease 355.99, mount 14.17, projection 21.27, watcher 0.21
- snapshot — clone 1120.09, lease 7252.00, mount 0.30, projection 75.26, skeleton 0.16, snapshot 1121.53, watcher 6735.38
- snapshot+roll — clone 643.98, index_wait 44.20, lease 4629.76, mount 0.04, projection 168.08, skeleton 7.82, snapshot 644.07, tree_diff 2.93, watcher 4254.05
- idle+roll — index_wait 0.04, lease 1418.59, projection 231.76, skeleton 2.13, tree_diff 1.13, watcher 1037.94
- 2a2e4163f582 new seed — 53577.2 ms, 2031.3 MB
- 773691966b64 new seed — 107331.3 ms, 1812.9 MB
- idle-7736919 new seed — 284609.1 ms, 1857.7 MB
