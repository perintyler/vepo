# Delta sequence on kernel

vepo 7a63a7d3a21851efe13694cd93085386a20d67c2 on Linux-7.0.0-1021-gcp-x86_64-with-glibc2.39, 8 CPUs. 5 measured rounds after 1 discarded, 10 transitions each. Times are ms, medians with (min–max).

## Per transition

| Method | n | Ready | Build | Time to passing output | Files rewritten |
|---|---:|---:|---:|---:|---:|
| plain | 50 | 103 (99–589) | 44 (43–46) | 148 (144–634) | 2 |
| worktree | 50 | 87 (83–127) | 44 (43–45) | 132 (128–173) | 2 |
| worktree-tuned | 50 | 4 (4–39) | 43 (41–44) | 48 (46–84) | 2 |
| reopen | 50 | 326 (324–334) | 44 (44–45) | 371 (369–380) | 2 |
| live | 50 | 6 (6–8) | 42 (41–44) | 50 (48–52) | 2 |
| live-noprewarm | 50 | 7 (6–8) | 43 (41–46) | 50 (48–54) | 2 |

## Whole sequence, setup and teardown charged

| Method | Runs | Allocate | First cold build | Transitions | Teardown | Total | Payback vs worktree |
|---|---:|---:|---:|---:|---:|---:|---:|
| plain | 5 | 8,169 (8,159–8,188) | 48 (47–49) | 1,927 (1,715–1,962) | 1,873 | 12,020 (11,825–12,051) | never |
| worktree | 5 | 251 (249–254) | 44 (44–45) | 1,393 (1,355–1,503) | 21 | 1,712 (1,676–1,819) | — |
| worktree-tuned | 5 | 71 (71–72) | 44 (43–44) | 613 (509–721) | 20 | 748 (646–857) | 0.0 transitions |
| reopen | 5 | 2,201 (2,178–2,257) | 45 (45–46) | 3,713 (3,704–3,729) | 1,739 | 7,716 (7,689–7,761) | never |
| live | 5 | 2,225 (2,186–2,228) | 45 (45–45) | 497 (494–501) | 1,736 | 4,488 (4,431–4,558) | 23.9 transitions |
| live-noprewarm | 5 | 2,189 (2,168–2,247) | 45 (45–45) | 501 (495–517) | 1,714 | 4,463 (4,396–4,524) | 23.7 transitions |

## Memory and disk

| Method | Lease idle RSS MB | Lease peak RSS MB | target/ MB | Volume growth MB |
|---|---:|---:|---:|---:|
| plain | — | — | — | 1,459.8 |
| worktree | — | — | — | 0.0 |
| worktree-tuned | — | — | — | 0.0 |
| reopen | 1,061.8 | 2,736.9 | — | -780.1 |
| live | 1,051.3 | 2,682.0 | — | 31.8 |
| live-noprewarm | 35.5 | 35.7 | — | 48.4 |

## Untracked file written before a transition

| Method | Runs | Visible in next Delta | Recorded in worker Delta | Next build passed | git clean ms |
|---|---:|---:|---:|---:|---:|
| plain | 5 | 5 | 0 | 5 | 89.8 |
| worktree | 5 | 5 | 0 | 5 | 21.0 |
| worktree-tuned | 5 | 5 | 0 | 5 | 2.2 |
| reopen | 5 | 0 | 0 | 5 | — |
| live | 5 | 0 | 0 | 5 | — |
| live-noprewarm | 5 | 0 | 0 | 5 | — |

