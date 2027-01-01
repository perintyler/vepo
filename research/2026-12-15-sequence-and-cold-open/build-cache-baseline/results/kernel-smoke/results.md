# Delta sequence on kernel

vepo 0.1.0 (da5f17b, clean) (binary sha256 e7ed87d9ba6c), harness ef675e84d589, on Linux-7.0.0-1021-gcp-x86_64-with-glibc2.39, 8 CPUs. 1 measured rounds after 0 discarded, 10 transitions each. Times are ms, medians with (min–max).

## Per transition

| Method | n | Ready | Build | Time to passing output | Files rewritten |
|---|---:|---:|---:|---:|---:|
| plain-tuned | 10 | 79 (78–474) | 46 (45–47) | 126 (124–522) | 2 |
| worktree-tuned | 10 | 38 (5–38) | 46 (45–46) | 84 (50–85) | 2 |
| live | 10 | 8 (8–8) | 46 (45–46) | 54 (53–55) | 2 |

## Whole sequence, setup and teardown charged

| Method | Runs | Allocate | First cold build | Transitions | Teardown | Total | Payback vs worktree |
|---|---:|---:|---:|---:|---:|---:|---:|
| plain-tuned | 1 | 8,239 (8,239–8,239) | 46 (46–46) | 1,653 (1,653–1,653) | 2,002 | 11,940 (11,940–11,940) | never |
| worktree-tuned | 1 | 73 (73–73) | 46 (46–46) | 810 (810–810) | 20 | 949 (949–949) | never |
| live | 1 | 2,272 (2,272–2,272) | 46 (46–46) | 543 (543–543) | 1,761 | 4,623 (4,623–4,623) | never |

## Memory and disk

| Method | Lease idle RSS MB | Lease peak RSS MB | target/ MB | Volume growth MB |
|---|---:|---:|---:|---:|
| plain-tuned | — | — | — | 992.5 |
| worktree-tuned | — | — | — | -71.4 |
| live | 1,082.0 | 2,637.2 | — | -825.0 |

## Untracked file written before a transition

| Method | Runs | Visible in next Delta | Recorded in worker Delta | Next build passed | git clean ms |
|---|---:|---:|---:|---:|---:|
| plain-tuned | 1 | 1 | 0 | 1 | 94.9 |
| worktree-tuned | 1 | 1 | 0 | 1 | 2.4 |
| live | 1 | 0 | 0 | 1 | — |

