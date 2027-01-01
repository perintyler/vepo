# Delta sequence on kernel

vepo 0.1.0 (da5f17b, clean) (binary sha256 e7ed87d9ba6c), harness ef675e84d589, on Linux-7.0.0-1021-gcp-x86_64-with-glibc2.39, 8 CPUs. 5 measured rounds after 1 discarded, 10 transitions each. Times are ms, medians with (min–max).

## Per transition

| Method | n | Ready | Build | Time to passing output | Files rewritten |
|---|---:|---:|---:|---:|---:|
| plain-tuned | 50 | 79 (77–553) | 46 (45–46) | 125 (123–599) | 2 |
| worktree-tuned | 50 | 38 (4–39) | 46 (45–52) | 85 (50–86) | 2 |
| live | 50 | 8 (7–8) | 45 (44–46) | 54 (53–55) | 2 |

## Whole sequence, setup and teardown charged

| Method | Runs | Allocate | First cold build | Transitions | Teardown | Total | Payback vs worktree |
|---|---:|---:|---:|---:|---:|---:|---:|
| plain-tuned | 5 | 8,230 (8,202–8,263) | 48 (47–50) | 1,681 (1,564–1,725) | 1,913 | 11,874 (11,753–11,983) | never |
| worktree-tuned | 5 | 73 (73–77) | 46 (46–49) | 749 (581–812) | 20 | 895 (720–951) | never |
| live | 5 | 2,257 (2,215–2,304) | 47 (46–47) | 539 (536–542) | 1,779 | 4,625 (4,606–4,700) | never |

## Memory and disk

| Method | Lease idle RSS MB | Lease peak RSS MB | target/ MB | Volume growth MB |
|---|---:|---:|---:|---:|
| plain-tuned | — | — | — | 1,466.4 |
| worktree-tuned | — | — | — | 0.0 |
| live | 1,071.5 | 2,632.2 | — | -730.5 |

## Untracked file written before a transition

| Method | Runs | Visible in next Delta | Recorded in worker Delta | Next build passed | git clean ms |
|---|---:|---:|---:|---:|---:|
| plain-tuned | 5 | 5 | 0 | 5 | 93.7 |
| worktree-tuned | 5 | 5 | 0 | 5 | 2.3 |
| live | 5 | 0 | 0 | 5 | — |

