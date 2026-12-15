# Delta sequence on ripgrep

vepo 7a63a7d3a21851efe13694cd93085386a20d67c2 on Linux-7.0.0-1021-gcp-x86_64-with-glibc2.39, 8 CPUs. 5 measured rounds after 1 discarded, 10 transitions each. Times are ms, medians with (min–max).

## Per transition

| Method | n | Ready | Build | Time to passing output | Files rewritten |
|---|---:|---:|---:|---:|---:|
| plain | 50 | 4 (3–12) | 800 (501–896) | 811 (512–907) | 2 |
| worktree | 50 | 4 (3–12) | 797 (495–924) | 808 (506–935) | 2 |
| reopen | 50 | 21 (18–23) | 819 (506–903) | 848 (531–933) | 2 |
| live | 50 | 8 (7–10) | 809 (505–906) | 824 (521–923) | 2 |
| live-noprewarm | 50 | 8 (7–9) | 809 (506–914) | 825 (521–931) | 2 |

## Whole sequence, setup and teardown charged

| Method | Runs | Allocate | First cold build | Transitions | Teardown | Total | Payback vs worktree |
|---|---:|---:|---:|---:|---:|---:|---:|
| plain | 5 | 20 (20–21) | 6,827 (6,809–6,852) | 7,538 (7,510–7,548) | 89 | 14,470 (14,445–14,504) | 0.0 transitions |
| worktree | 5 | 21 (21–22) | 6,844 (6,774–6,888) | 7,543 (7,494–7,669) | 86 | 14,511 (14,412–14,550) | — |
| reopen | 5 | 21 (20–22) | 6,874 (6,805–6,924) | 7,817 (7,796–7,866) | 90 | 14,795 (14,782–14,850) | never |
| live | 5 | 22 (20–162) | 6,908 (6,853–6,967) | 7,711 (7,653–7,745) | 94 | 14,747 (14,620–14,913) | never |
| live-noprewarm | 5 | 22 (20–22) | 6,900 (6,809–6,947) | 7,687 (7,663–7,714) | 94 | 14,702 (14,593–14,764) | never |

## Memory and disk

| Method | Lease idle RSS MB | Lease peak RSS MB | target/ MB | Volume growth MB |
|---|---:|---:|---:|---:|
| plain | — | — | 445.9 | 0.0 |
| worktree | — | — | 446.0 | 0.0 |
| reopen | 28.5 | 28.5 | 446.0 | 0.6 |
| live | 28.5 | 30.1 | 446.0 | -0.2 |
| live-noprewarm | 15.2 | 16.9 | 446.0 | -0.2 |

## Untracked file written before a transition

| Method | Runs | Visible in next Delta | Recorded in worker Delta | Next build passed | git clean ms |
|---|---:|---:|---:|---:|---:|
| plain | 5 | 5 | 0 | 5 | 1.7 |
| worktree | 5 | 5 | 0 | 5 | 1.8 |
| reopen | 5 | 0 | 0 | 5 | — |
| live | 5 | 0 | 0 | 5 | — |
| live-noprewarm | 5 | 0 | 0 | 5 | — |

## Cargo.toml and Cargo.lock change, then back

| Method | Runs | To changed lockfile, passing | Back, passing | Same lease process |
|---|---:|---:|---:|---:|
| plain | 5 | 1,851 | 454 | — |
| worktree | 5 | 1,884 | 453 | — |
| reopen | 5 | 1,913 | 479 | 0 |
| live | 5 | 1,856 | 461 | 5 |
| live-noprewarm | 5 | 1,886 | 463 | 5 |

Stale-build trap: {"cargo_kept_stale_binary_after_backdated_restore": false, "leftover_v2_binary_fails_v1_check": true}

