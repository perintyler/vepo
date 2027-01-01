# Delta sequence on ripgrep

vepo 7a63a7d3a21851efe13694cd93085386a20d67c2 on Linux-7.0.0-1021-gcp-x86_64-with-glibc2.39, 8 CPUs. 5 measured rounds after 1 discarded, 10 transitions each. Times are ms, medians with (min–max).

## Per transition

| Method | n | Ready | Build | Time to passing output | Files rewritten |
|---|---:|---:|---:|---:|---:|
| worktree | 50 | 4 (3–12) | 797 (497–1,054) | 809 (508–1,065) | 2 |
| reopen | 50 | 17 (15–21) | 760 (471–855) | 787 (496–880) | 2 |
| live | 50 | 9 (8–10) | 757 (470–848) | 773 (486–866) | 2 |

## Whole sequence, setup and teardown charged

| Method | Runs | Allocate | First cold build | Transitions | Teardown | Total | Payback vs worktree |
|---|---:|---:|---:|---:|---:|---:|---:|
| worktree | 5 | 22 (21–22) | 6,766 (6,693–6,815) | 7,620 (7,506–7,681) | 84 | 14,449 (14,426–14,533) | — |
| reopen | 5 | 27 (25–30) | 3,091 (3,078–3,145) | 7,319 (7,289–7,324) | 11 | 10,441 (10,434–10,508) | 0.0 transitions |
| live | 5 | 27 (25–28) | 3,135 (3,109–3,187) | 7,208 (7,203–7,243) | 13 | 10,395 (10,359–10,433) | 0.0 transitions |

## Memory and disk

| Method | Lease idle RSS MB | Lease peak RSS MB | target/ MB | Volume growth MB |
|---|---:|---:|---:|---:|
| worktree | — | — | 446.0 | 0.0 |
| reopen | 29.4 | 29.4 | 0.0 | 0.4 |
| live | 29.2 | 30.8 | 0.0 | 0.4 |

## Untracked file written before a transition

| Method | Runs | Visible in next Delta | Recorded in worker Delta | Next build passed | git clean ms |
|---|---:|---:|---:|---:|---:|
| worktree | 5 | 5 | 0 | 5 | 1.8 |
| reopen | 5 | 0 | 0 | 5 | — |
| live | 5 | 0 | 0 | 5 | — |

## Cargo.toml and Cargo.lock change, then back

| Method | Runs | To changed lockfile, passing | Back, passing | Same lease process |
|---|---:|---:|---:|---:|
| worktree | 5 | 1,844 | 452 | — |
| reopen | 5 | 1,852 | 438 | 0 |
| live | 5 | 1,849 | 427 | 5 |

Stale-build trap: {"cargo_kept_stale_binary_after_backdated_restore": false, "leftover_v2_binary_fails_v1_check": true}

