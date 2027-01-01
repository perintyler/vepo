> **Explore-tier run: not for docs or the README.** Published numbers come from `--tier proof`.
> **Noisy run: not for docs or the README.** load 5.20 at end is above 5.0 (0.5 x 8 cores + 1 for the harness itself).

> **More than one filesystem is involved** (work btrfs, fixtures btrfs, tmp ext2/ext3, vepo_home_cache ext2/ext3). Check that every tool's data and build output sit on the same one.

vepo binary: `da5f17b`, sha256 `e7ed87d9ba6c7383`.

### linux: open 1

Noise floor: 0.5% (`vepo slot (cold pool)` run twice in the same loop). A difference smaller than that, or than 5%, is a tie.

| Tool | Median | p25–p75 | p95 | Max | n | CPU | Quiet after | Peak RSS | Idle RSS | Result |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| vepo slot (cold pool) | 2238.7 ms (835.3× best; noise floor 0.5%) | 2209.0–2524.9 | 2524.9 (= max) | 2524.9 ms | 3 | 6246.3 ms | 0.0 ms | 42.7 MB | 33.6 MB | ok |
| vepo slot (warm pool) | 316.3 ms (118.0× best; noise floor 0.5%) | 315.5–316.8 | 316.8 (= max) | 316.8 ms | 3 | 313.5 ms | 0.0 ms | 41.5 MB | 19.3 MB | ok |
| vepo new (no directory) | 2.7 ms | 2.6–2.7 | 2.7 (= max) | 2.7 ms | 3 | 2.5 ms | 0.0 ms | 41.5 MB | 0.0 MB | ok |
| vepo slot (cold pool) [noise control] | 2249.1 ms | 2232.7–2297.2 | 2297.2 (= max) | 2297.2 ms | 3 | 6266.3 ms | 0.0 ms | 42.0 MB | 33.5 MB | ok |

### linux: search literal

Noise floor: 0.3% (`vepo grep (cold index)` run twice in the same loop). A difference smaller than that, or than 5%, is a tie.

| Tool | Median | p25–p75 | p95 | Max | n | CPU | Quiet after | Peak RSS | Idle RSS | Result |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| vepo grep (cold index) | 434.8 ms (5.0× best; noise floor 0.3%) | 434.7–440.6 | 440.6 (= max) | 440.6 ms | 3 | 49789.0 ms | 8193.8 ms | 2587.3 MB | 0.0 MB | ok |
| vepo grep (warm index) | 87.8 ms | 86.8–88.1 | 88.1 (= max) | 88.1 ms | 3 | 105.3 ms | 0.0 ms | 103.0 MB | 0.0 MB | ok |
| vepo grep (cold index) [noise control] | 436.1 ms | 432.7–440.6 | 440.6 (= max) | 440.6 ms | 3 | 49932.4 ms | 8241.7 ms | 2559.8 MB | 0.0 MB | ok |

### linux: search regex

Noise floor: 0.3% (`vepo grep (cold index)` run twice in the same loop). A difference smaller than that, or than 5%, is a tie.

| Tool | Median | p25–p75 | p95 | Max | n | CPU | Quiet after | Peak RSS | Idle RSS | Result |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| vepo grep (cold index) | 437.0 ms (3.2× best; noise floor 0.3%) | 433.4–437.3 | 437.3 (= max) | 437.3 ms | 3 | 49916.7 ms | 8236.6 ms | 2581.8 MB | 0.0 MB | ok |
| vepo grep (warm index) | 135.4 ms | 135.3–136.4 | 136.4 (= max) | 136.4 ms | 3 | 425.3 ms | 0.0 ms | 119.3 MB | 0.0 MB | ok |
| vepo grep (cold index) [noise control] | 438.4 ms | 438.1–440.0 | 440.0 (= max) | 440.0 ms | 3 | 49896.1 ms | 8183.8 ms | 2597.8 MB | 0.0 MB | ok |

— = not measured. p95 is the maximum where n < 20 (nearest rank, no interpolation). CPU is user + system over the tool's process tree, including what it leaves running. Quiet after is how long that took to go idle once the command returned.
