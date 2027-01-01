# Everyday workflow evidence

[Summary](README.md) · [Methods](METHODS.md) · [Ledger audit](audit.py)

## Fresh task after releasing a staged Slot

| Filesystem | Binary | Staged content inherited | Unstaged controls clean | Original working files restored |
|---|---|---:|---:|---:|
| APFS | Upstream | 15/15 | 3/3 | 18/18 |
| APFS | Preview | 15/15 | 3/3 | 18/18 |
| ext4 | Upstream | 15/15 | 3/3 | 18/18 |
| ext4 | Preview | 15/15 | 3/3 | 18/18 |
| btrfs | Upstream | 15/15 | 3/3 | 18/18 |
| btrfs | Preview | 15/15 | 3/3 | 18/18 |

Each row covers five staged scenarios and one unstaged control repeated three times. Tests use the same physical Slot for A and B. A was then reopened. Correct working bytes and an incorrect index can coexist.

## Proposed preflight

| Filesystem | Policy | Trials | Unrelated write-tree includes A | Wrong HEAD | Wrong working files | Refused release | A preserved after refusal |
|---|---|---:|---:|---:|---:|---:|---:|
| apfs | Default | 18 | 12 | 0 | 0 | 0 | 0 |
| apfs | Refuse | 18 | 0 | 0 | 0 | 14 | 14 |
| btrfs | Default | 18 | 12 | 0 | 0 | 0 | 0 |
| btrfs | Refuse | 18 | 0 | 0 | 0 | 14 | 14 |
| ext4 | Default | 18 | 12 | 0 | 0 | 0 | 0 |
| ext4 | Refuse | 18 | 0 | 0 | 0 | 14 | 14 |

The preflight holds A open when its index or HEAD differs from the pinned base. B then gets a separate directory. Both builds contribute equally. The write-tree check compares the proposed tree to the original host base. No commit is sent to a remote.

## Timed loops

Every number below is in milliseconds unless marked otherwise. Parentheses show the range across rounds. Ready includes the first clean status. Active is the time from the first edit through the return status, including the test. Retask includes release, reuse and first clean status of the second task. The total adds timed steps within each run before calculating the median. RSS is sampled. Pool size is allocated KiB from du converted to MiB.

### apfs-kernel-pilot

[Environment](apfs-kernel-pilot.json) · [Raw observations](apfs-kernel-pilot.jsonl) · load 25.91 → 43.43 · 6 rows

Excluded from timing comparisons. Noise flag True, exit 0, 0 failed rows.

### apfs-vue-pilot

[Environment](apfs-vue-pilot.json) · [Raw observations](apfs-vue-pilot.jsonl) · load 43.31 → 48.06 · 5 rows

Excluded from timing comparisons. Noise flag True, exit 0, 0 failed rows.

### btrfs-kernel

[Environment](btrfs-kernel.json) · [Raw observations](btrfs-kernel.jsonl) · load 0.92 → 1.89 · 18 rows

| Method | Ready | First status | Focused test | Active | Retask | Complete loop |
|---|---:|---:|---:|---:|---:|---:|
| Git | 10,887.2 (10,444.2–10,944.1) | 591.0 | 334.0 | 1,070.0 | 386.3 | 15,039.3 (14,944.8–15,509.4) |
| Configured Git | 10,716.6 (10,568.3–11,671.5) | 434.3 | 358.6 | 1,201.6 | 315.2 | 15,641.2 (15,272.6–16,343.0) |
| Worktrunk | 19,044.4 (17,695.8–22,195.6) | 460.8 | 57.2 | 882.4 | 356.8 | 24,239.9 (22,618.1–27,291.1) |
| Vepo upstream | 3,724.6 (3,616.7–3,853.9) | 323.5 | 78.6 | 961.3 | 655.1 | 5,622.9 (5,615.9–5,736.3) |
| Vepo preview | 3,635.4 (3,628.2–3,644.9) | 310.5 | 56.9 | 928.2 | 654.5 | 5,552.9 (5,509.6–5,579.7) |
| Sparse Git | 405.9 (391.1–414.9) | 109.9 | 56.2 | 612.5 | 125.8 | 1,265.9 (1,206.7–1,268.0) |

| Method | Open | Edit + stage | Dirty status | Both diffs | Away + return | Discard edits | Final cleanup | Peak RSS MiB | Retained pool MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Git | 10,248.2 | 87.3 | 245.1 | 37.4 | 417.4 | 74.3 | 2,978.9 | 489.7 | — |
| Configured Git | 10,150.3 | 244.6 | 215.9 | 39.0 | 407.6 | 42.3 | 3,098.0 | 489.6 | — |
| Worktrunk | 18,677.1 | 89.8 | 242.5 | 38.4 | 437.5 | 75.0 | 3,713.8 | 502.6 | — |
| Vepo upstream | 3,395.5 | 99.6 | 254.3 | 74.7 | 465.2 | 76.6 | 199.9 | 434.4 | 1,832.5 |
| Vepo preview | 3,324.9 | 113.9 | 259.6 | 63.0 | 470.0 | 90.7 | 196.2 | 435.2 | 1,832.5 |
| Sparse Git | 296.0 | 104.9 | 111.1 | 39.9 | 296.3 | 78.1 | 36.6 | 177.2 | — |

### btrfs-vue

[Environment](btrfs-vue.json) · [Raw observations](btrfs-vue.jsonl) · load 1.07 → 0.92 · 25 rows

| Method | Ready | First status | Focused test | Active | Retask | Complete loop |
|---|---:|---:|---:|---:|---:|---:|
| Git | 98.3 (81.0–101.3) | 35.4 | 1,091.3 | 1,196.0 | 9.7 | 1,335.5 (1,262.0–1,395.7) |
| Configured Git | 95.2 (93.4–102.4) | 34.7 | 1,109.0 | 1,222.6 | 9.6 | 1,358.6 (1,345.9–1,368.7) |
| Worktrunk | 160.9 (125.6–337.5) | 35.4 | 1,087.2 | 1,218.7 | 9.7 | 1,448.1 (1,425.9–1,613.1) |
| Vepo upstream | 929.5 (898.3–984.4) | 4.9 | 1,167.3 | 1,193.4 | 1,295.5 | 3,470.0 (3,373.0–3,485.0) |
| Vepo preview | 918.6 (912.0–947.8) | 4.9 | 1,168.9 | 1,198.4 | 1,303.9 | 3,428.1 (3,405.0–3,505.2) |

| Method | Open | Edit + stage | Dirty status | Both diffs | Away + return | Discard edits | Final cleanup | Peak RSS MiB | Retained pool MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Git | 62.9 | 34.6 | 35.4 | 4.1 | 39.7 | 2.9 | 28.7 | 241.3 | — |
| Configured Git | 60.5 | 33.3 | 35.5 | 4.2 | 40.2 | 2.6 | 28.3 | 237.8 | — |
| Worktrunk | 125.1 | 33.7 | 35.7 | 4.1 | 54.2 | 2.8 | 68.9 | 237.5 | — |
| Vepo upstream | 924.6 | 3.0 | 5.5 | 4.6 | 12.7 | 2.7 | 9.2 | 284.5 | 388.2 |
| Vepo preview | 913.5 | 3.0 | 6.0 | 5.2 | 13.0 | 2.8 | 12.9 | 272.3 | 388.2 |

### ext4-full

[Environment](ext4-full.json) · [Raw observations](ext4-full.jsonl) · load 1.38 → 1.13 · 12 rows

The host includes 11 package-level dependency directories. The harness checked all eleven directories in every worktree.

- Git shared the host pnpm root in all trials. No marker was written to the shared installation.
- Vepo upstream shared the host pnpm root in 0/3 trials. The probe marker remained in 0 trials.
- Git, private copy shared the host pnpm root in 0/3 trials. The probe marker remained in 3 trials.
- Vepo preview shared the host pnpm root in 0/3 trials. The probe marker remained in 0 trials.

| Method | Ready | First status | Focused test | Active | Retask | Complete loop |
|---|---:|---:|---:|---:|---:|---:|
| Git | 93.0 (91.0–101.6) | 36.7 | 1,159.0 | 1,272.1 | 10.4 | 1,399.4 (1,381.1–1,554.0) |
| Vepo upstream | 1,232.0 (1,195.2–1,366.9) | 4.9 | 1,191.9 | 1,216.0 | 1,526.4 | 3,980.9 (3,907.7–4,216.7) |
| Git, private copy | 921.6 (918.6–929.7) | 37.8 | 1,191.2 | 1,213.2 | 9.3 | 2,498.7 (2,424.2–2,530.0) |
| Vepo preview | 1,253.2 (1,222.7–1,529.0) | 4.9 | 1,155.2 | 1,196.4 | 1,492.0 | 3,990.4 (3,836.6–4,231.7) |

| Method | Open | Edit + stage | Dirty status | Both diffs | Away + return | Discard edits | Final cleanup | Peak RSS MiB | Retained pool MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Git | 56.3 | 33.8 | 35.1 | 4.5 | 39.6 | 3.0 | 21.2 | 250.1 | — |
| Vepo upstream | 1,227.3 | 3.1 | 5.5 | 5.0 | 13.0 | 2.7 | 13.3 | 279.6 | 400.4 |
| Git, private copy | 883.8 | 3.0 | 5.1 | 4.1 | 10.0 | 2.7 | 357.5 | 250.8 | — |
| Vepo preview | 1,248.1 | 3.6 | 6.5 | 8.1 | 12.0 | 2.4 | 11.9 | 278.6 | 400.4 |

### ext4-kernel-repeat

[Environment](ext4-kernel-repeat.json) · [Raw observations](ext4-kernel-repeat.jsonl) · load 1.63 → 1.77 · 18 rows

| Method | Ready | First status | Focused test | Active | Retask | Complete loop |
|---|---:|---:|---:|---:|---:|---:|
| Git | 9,441.3 (9,379.3–9,663.9) | 1,097.9 | 56.3 | 929.3 | 342.6 | 13,367.8 (12,405.2–13,403.0) |
| Configured Git | 9,631.5 (8,630.5–10,105.9) | 1,041.5 | 59.0 | 1,320.2 | 327.0 | 13,176.1 (12,134.9–15,096.1) |
| Worktrunk | 9,338.1 (8,931.7–9,736.8) | 1,030.3 | 443.0 | 2,319.8 | 381.0 | 13,380.6 (12,881.1–15,090.3) |
| Vepo upstream | 3,713.8 (3,547.4–3,935.5) | 293.4 | 93.8 | 1,303.8 | 715.2 | 6,081.7 (5,730.5–6,622.4) |
| Vepo preview | 3,683.3 (3,564.5–3,739.0) | 331.9 | 65.7 | 1,125.7 | 718.4 | 5,804.1 (5,728.7–5,931.3) |
| Sparse Git | 380.6 (368.9–386.6) | 108.2 | 56.6 | 585.7 | 138.6 | 1,153.3 (1,043.7–1,181.2) |

| Method | Open | Edit + stage | Dirty status | Both diffs | Away + return | Discard edits | Final cleanup | Peak RSS MiB | Retained pool MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Git | 8,343.4 | 126.5 | 254.4 | 36.5 | 385.9 | 66.5 | 1,864.1 | 489.8 | — |
| Configured Git | 8,384.4 | 63.7 | 594.9 | 37.7 | 418.0 | 38.6 | 1,921.1 | 489.8 | — |
| Worktrunk | 8,565.2 | 612.5 | 595.6 | 35.3 | 450.6 | 65.9 | 1,701.5 | 502.9 | — |
| Vepo upstream | 3,423.4 | 215.4 | 299.0 | 41.8 | 589.4 | 107.1 | 230.0 | 448.9 | 1,858.0 |
| Vepo preview | 3,350.5 | 140.3 | 299.4 | 39.1 | 571.7 | 77.9 | 208.6 | 453.9 | 1,858.0 |
| Sparse Git | 272.3 | 96.8 | 101.5 | 41.9 | 292.0 | 36.9 | 23.2 | 177.6 | — |

### ext4-kernel

[Environment](ext4-kernel.json) · [Raw observations](ext4-kernel.jsonl) · load 0.62 → 3.39 · 18 rows

Excluded from timing comparisons. Noise flag True, exit 0, 0 failed rows.

### ext4-private

[Environment](ext4-private.json) · [Raw observations](ext4-private.jsonl) · load 1.77 → 1.5 · 9 rows

Dependency probe still present on reuse by method (count over all rounds) — git 3, main 0, fresh 0.

| Method | Ready | First status | Focused test | Active | Retask | Complete loop |
|---|---:|---:|---:|---:|---:|---:|
| Git, kept private copy | 964.8 (873.2–1,057.5) | 34.9 | 1,247.1 | 1,357.0 | 9.6 | 2,605.8 (2,571.8–2,992.0) |
| Vepo upstream | 1,232.0 (1,204.9–1,378.6) | 5.1 | 1,198.7 | 1,225.0 | 1,510.9 | 3,953.4 (3,903.4–4,542.1) |
| Git, renewed copy | 871.3 (835.2–898.9) | 36.4 | 1,223.9 | 1,244.9 | 1,162.3 | 3,618.4 (3,598.5–3,825.6) |

| Method | Open | Edit + stage | Dirty status | Both diffs | Away + return | Discard edits | Final cleanup | Peak RSS MiB | Retained pool MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Git, kept private copy | 929.0 | 3.0 | 5.0 | 4.0 | 10.3 | 2.8 | 371.2 | 247.9 | — |
| Vepo upstream | 1,226.9 | 3.2 | 5.6 | 4.2 | 13.4 | 2.9 | 13.6 | 272.6 | 400.1 |
| Git, renewed copy | 835.4 | 2.6 | 4.9 | 3.6 | 9.6 | 2.5 | 373.4 | 234.9 | — |

### ext4-vue

[Environment](ext4-vue.json) · [Raw observations](ext4-vue.jsonl) · load 1.94 → 1.07 · 25 rows

| Method | Ready | First status | Focused test | Active | Retask | Complete loop |
|---|---:|---:|---:|---:|---:|---:|
| Git | 88.7 (87.9–89.3) | 35.5 | 1,101.3 | 1,213.4 | 9.0 | 1,331.3 (1,281.0–1,960.5) |
| Configured Git | 88.3 (87.7–88.9) | 35.7 | 1,088.7 | 1,199.1 | 8.4 | 1,315.3 (1,244.5–1,375.4) |
| Worktrunk | 115.9 (107.1–120.1) | 35.9 | 1,075.0 | 1,197.8 | 8.9 | 1,379.2 (1,335.4–1,379.5) |
| Vepo upstream | 1,199.3 (1,144.7–1,356.2) | 4.8 | 1,107.8 | 1,130.6 | 1,468.0 | 3,808.4 (3,744.6–4,075.5) |
| Vepo preview | 1,203.5 (1,172.7–1,254.7) | 4.8 | 1,120.6 | 1,145.5 | 1,458.0 | 3,826.7 (3,787.3–3,882.5) |

| Method | Open | Edit + stage | Dirty status | Both diffs | Away + return | Discard edits | Final cleanup | Peak RSS MiB | Retained pool MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Git | 53.0 | 33.2 | 34.5 | 3.9 | 39.1 | 2.6 | 18.2 | 249.8 | — |
| Configured Git | 52.4 | 33.1 | 34.6 | 4.0 | 38.8 | 2.4 | 18.1 | 245.6 | — |
| Worktrunk | 80.1 | 33.3 | 34.5 | 4.0 | 50.4 | 2.6 | 49.6 | 241.0 | — |
| Vepo upstream | 1,194.8 | 3.1 | 5.0 | 4.9 | 12.3 | 2.6 | 12.8 | 286.6 | 400.1 |
| Vepo preview | 1,197.9 | 2.9 | 5.1 | 4.1 | 12.1 | 2.4 | 11.8 | 281.6 | 400.1 |


## Primary workspace and experimental build

| Source | Dirty switches leaking into B | Marker in git add -A | Blocked switches still creating B | Host stayed clean |
|---|---:|---:|---:|---:|
| [apfs-primary](apfs-primary.jsonl) | 4/4 | 2/2 | 4/4 | 10/10 |
| [btrfs-primary](btrfs-primary.jsonl) | 4/4 | 2/2 | 4/4 | 10/10 |
| [experiment-primary](experiment-primary.jsonl) | 0/2 | 1/1 | 0/2 | 5/5 |
| [ext4-primary](ext4-primary.jsonl) | 4/4 | 2/2 | 4/4 | 10/10 |
| [linux-experiment-primary](linux-experiment-primary.jsonl) | 0/2 | 1/1 | 0/2 | 5/5 |

[experiment-release](experiment-release.jsonl) passed 18/18 disposable release scenarios. Fourteen refusals kept the original task available. Four releases with no staged work completed.

[linux-experiment-release](linux-experiment-release.jsonl) passed 18/18 disposable release scenarios. Fourteen refusals kept the original task available. Four releases with no staged work completed.

The first-pass archive demonstrates why switching to the current ref needs a separate test. Its candidate incorrectly projected stale bytes. The revised build must also pass the same-ref check above. The marker remains visible to Git in the primary workspace.

A separate check of the [installed build](installed/version.txt) reproduced five staged leaks out of five and passed the unstaged control. Both dirty primary switches contaminated the second ref. These observations are outside the main counts.
The [later installation](current/version.txt) after PR 28 also reproduced five staged leaks and both dirty workspace failures. The independently tested CLI copies had dirty version stamps.
