# Slot research

study, 97,376 files, macOS-15.8.3-arm64-arm-64bit-Mach-O. Fixture preparation took 4302 ms. Reused fixture = True.

All times are milliseconds. Total runs through the traversal. Git runs afterwards.

| Method | n | Open | First read | Compile + run | Traverse | Total | First Git | Disk MB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| sparse | 3 | 775.82 | 0.17 | 330.67 | 115.83 | 1222.59 | 38.18 | 24.97 |
| native | 3 | 6731.49 | 1.50 | 1005.43 | 387.03 | 8226.01 | 145.21 | -653.34 |
| lazy | 3 | 2672.09 | 4.19 | 569.45 | 617.80 | 3863.66 | 734.72 | 16.68 |
| snapshot | 3 | 3558.36 | 1.86 | 965.31 | 529.28 | 5053.93 | 56.24 | 5.05 |
| snapshot+roll | 3 | 3601.41 | 0.14 | 626.14 | 297.75 | 4523.75 | 51.95 | 13.89 |
| idle+roll | 3 | 3015.63 | 0.31 | 764.38 | 433.57 | 4097.98 | 87.04 | 0.10 |
| plain | 3 | 0.02 | 0.25 | 263.38 | 246.15 | 509.84 | 50.89 | 0.00 |

Nested diagnostic timings can overlap.

- native — lease 6730.94, projection 4213.98, skeleton 4198.83, watcher 3.42
- native exceeds the 722.01 ms opening budget. Hold for optimization.
- lazy — attach 827.91, index_init 678.47, lease 2671.00, mount 99.72, projection 1042.78, watcher 0.13
- lazy exceeds the 722.01 ms opening budget (attach alone exceeds budget). Hold for optimization.
- snapshot — clone 1.96, lease 3055.11, mount 499.54, projection 1109.29, skeleton 0.08, snapshot 502.78, watcher 2.45
- snapshot exceeds the 722.01 ms opening budget. Hold for optimization.
- snapshot+roll — clone 0.39, index_wait 0.01, lease 2839.93, mount 355.53, projection 1157.39, skeleton 15.16, snapshot 355.96, tree_diff 7.53, watcher 7.82
- snapshot+roll exceeds the 722.01 ms opening budget. Hold for optimization.
- idle+roll — index_wait 0.01, lease 3013.70, projection 570.78, skeleton 7.56, tree_diff 3.72, watcher 4.43
- idle+roll exceeds the 722.01 ms opening budget. Hold for optimization.
- 2a2e4163f582 new seed — 177773.9 ms, 2261.4 MB
- 773691966b64 new seed — 104614.2 ms, 1659.4 MB
- idle-7736919 new seed — 44948.6 ms, 106.3 MB
