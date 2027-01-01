# Delta sequence on kernel

vepo 7a63a7d3a21851efe13694cd93085386a20d67c2 on Linux-7.0.0-1021-gcp-x86_64-with-glibc2.39, 8 CPUs. 5 measured rounds after 1 discarded, 10 transitions each. Times are ms, medians with (min–max).

## Per transition

| Method | n | Ready | Build | Time to passing output | Files rewritten |
|---|---:|---:|---:|---:|---:|
| plain | 50 | 102 (98–375) | 44 (43–45) | 147 (142–420) | 2 |
| plain-tuned | 50 | 78 (74–584) | 44 (43–47) | 123 (119–629) | 2 |
| worktree-tuned | 50 | 37 (4–38) | 43 (42–44) | 81 (46–83) | 2 |
| live-noprewarm | 50 | 7 (6–8) | 43 (42–46) | 50 (48–55) | 2 |

## Whole sequence, setup and teardown charged

| Method | Runs | Allocate | First cold build | Transitions | Teardown | Total | Payback vs worktree |
|---|---:|---:|---:|---:|---:|---:|---:|
| plain | 5 | 8,165 (8,155–8,185) | 48 (46–51) | 1,776 (1,736–1,995) | 1,892 | 11,872 (11,824–12,115) | never |
| plain-tuned | 5 | 8,129 (8,118–8,168) | 45 (44–46) | 1,571 (1,549–1,727) | 1,870 | 11,638 (11,568–11,828) | never |
| worktree-tuned | 5 | 72 (72–72) | 44 (44–44) | 710 (643–806) | 20 | 850 (779–942) | never |
| live-noprewarm | 5 | 2,205 (2,205–2,245) | 45 (44–45) | 501 (499–508) | 1,711 | 4,471 (4,430–4,509) | never |

## Memory and disk

| Method | Lease idle RSS MB | Lease peak RSS MB | target/ MB | Volume growth MB |
|---|---:|---:|---:|---:|
| plain | — | — | — | 1,484.2 |
| plain-tuned | — | — | — | 557.1 |
| worktree-tuned | — | — | — | 0.0 |
| live-noprewarm | 35.4 | 35.7 | — | -860.0 |

## Untracked file written before a transition

| Method | Runs | Visible in next Delta | Recorded in worker Delta | Next build passed | git clean ms |
|---|---:|---:|---:|---:|---:|
| plain | 5 | 5 | 0 | 5 | 88.9 |
| plain-tuned | 5 | 5 | 0 | 5 | 89.4 |
| worktree-tuned | 5 | 5 | 0 | 5 | 2.2 |
| live-noprewarm | 5 | 0 | 0 | 5 | — |

