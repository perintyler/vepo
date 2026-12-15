# Kernel lifecycle

Medians in ms or decimal MB. Total includes normal teardown. Reset discards native pools and per-case caches after release.

| Method | n | Open | Read | Git | Search | Repeat | Compile | Run | Scan | Teardown | Total | Reset |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| plain | 3 | 0.01 | 0.22 | 50.95 | 49.44 | 9.72 | 68.52 | 1.03 | 94.32 | 0.01 | 278.38 | 0.04 |
| sparse | 3 | 358.00 | 0.07 | 11.19 | 9.91 | 9.81 | 64.56 | 0.83 | 102.66 | 20.45 | 596.46 | 0.07 |
| native | 3 | 6910.34 | 0.19 | 44.28 | 53.45 | 11.52 | 138.05 | 0.99 | 194.40 | 48.70 | 7656.47 | 4127.09 |
| lazy | 3 | 347.93 | 1.25 | 252.54 | 191.26 | 118.46 | 132.32 | 1.03 | 251.43 | 111.00 | 1588.91 | 1.50 |
| graph | 3 | 257.77 | 0.92 | 336.81 | 358.59 | 190.02 | 123.70 | 2.96 | 310.87 | 99.03 | 1938.99 | 0.76 |
| snapshot | 3 | 6790.28 | 0.22 | 207.37 | 196.65 | 12.87 | 202.62 | 4.22 | 256.69 | 1697.74 | 10618.04 | 1.37 |
| snapshot+roll | 3 | 3151.76 | 0.17 | 44.99 | 218.11 | 15.13 | 149.50 | 1.74 | 210.54 | 847.29 | 4646.63 | 1.42 |
| warm | 3 | 888.75 | 0.23 | 138.70 | 219.37 | 13.98 | 127.56 | 3.42 | 291.93 | 44.01 | 1913.60 | 1.10 |
| live | 3 | 20.22 | 0.11 | 47.64 | 95.87 | 14.61 | 77.43 | 1.04 | 94.39 | 10.69 | 469.03 | 0.13 |

| Method | Lease RSS at open | Lease RSS at end | Git peak | Search peak | Compiler peak | Disk at open | Disk before release | Disk after release |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| plain | — | — | — | — | — | 0.00 | 0.00 | 0.00 |
| sparse | — | — | — | — | — | 0.00 | 0.00 | 0.00 |
| native | 197.24 | 325.88 | — | — | — | 17.20 | 17.20 | 17.20 |
| lazy | 15.27 | 23.99 | — | — | — | 0.00 | 0.00 | 0.00 |
| graph | 16.63 | 24.27 | — | — | — | 0.00 | 0.00 | 0.00 |
| snapshot | 226.10 | 310.84 | — | — | — | -3.17 | -3.17 | -3.17 |
| snapshot+roll | 172.01 | 303.35 | — | — | — | -4.10 | -4.10 | -4.10 |
| warm | 173.61 | 310.93 | — | — | — | 0.00 | 0.00 | 0.00 |
| live | 971.75 | 971.75 | — | — | — | 0.00 | 0.00 | 0.00 |

The VM returned the same 55.46 MB high-water mark for all three commands. The table omits those inconclusive readings. The original numbers are in [the raw samples](life-full.json).
