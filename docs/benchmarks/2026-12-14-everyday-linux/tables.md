> **Exploratory, not proof: not for the README or GOAL.md.**
>
> - vue: no tier recorded (predates tiers), not proof [vue.json]
> - vue: no vepo revision recorded (meta.binary from `vepo --version`) [vue.json]
> - linux: no tier recorded (predates tiers), not proof [linux.json]
> - linux: no vepo revision recorded (meta.binary from `vepo --version`) [linux.json]
> - chromium: no tier recorded (predates tiers), not proof [chromium.json]
> - chromium: no vepo revision recorded (meta.binary from `vepo --version`) [chromium.json]


## vue (705 tracked files)

| Operation | git (single checkout) | git (tuned) | jj | jj (watchman) | vepo |
|---|---:|---:|---:|---:|---:|
| status: clean | **3.3 ms** | 23.1 ms | 15.9 ms | 13.0 ms | 4.4 ms |
| status: 100 edited | **3.4 ms** | 22.9 ms | 20.0 ms | 18.7 ms | 4.8 ms |
| status: cold | **3.5 ms** | 180.5 ms | 16.2 ms | 172.2 ms | 4.6 ms |
| diff: clean | **2.2 ms** | 21.9 ms | 16.0 ms | 14.0 ms | 2.9 ms |
| diff: 100 edited | **14.5 ms** | 34.0 ms | 44.1 ms | 39.8 ms | 25.3 ms |
| diff: cold | **2.3 ms** | 174.0 ms | 17.2 ms | 170.8 ms | 3.1 ms |

| Operation | git (single checkout) | git (tuned) | jj | vepo |
|---|---:|---:|---:|---:|
| history: log of a directory | 48.8 ms | **34.3 ms** | 408.5 ms | n/a |
| history: log -1 of a file | 3.9 ms | **2.5 ms** | 23.8 ms | n/a |
| history: blame of a large file | **55.4 ms** | 76.8 ms | 266.5 ms | n/a |
| record: 10 edited files | **9.8 ms** | 52.7 ms | 33.0 ms | 26.6 ms |

| Operation | git (single checkout) | git worktree | vepo slot (git inside) |
|---|---:|---:|---:|
| in a Slot, git status: clean | **3.4 ms** | 3.5 ms | 4.3 ms |
| in a Slot, git status: 100 edited | **3.5 ms** | **3.5 ms** | 4.2 ms |
| in a Slot, git diff: clean | 2.2 ms | 2.3 ms | **2.2 ms** |
| in a Slot, git diff: 100 edited | 14.3 ms | **14.0 ms** | 16.4 ms |

## linux (97,402 tracked files)

| Operation | git (single checkout) | git (tuned) | git (tuned, sparse: lib/) | jj | jj (watchman) | vepo |
|---|---:|---:|---:|---:|---:|---:|
| status: clean | 167.7 ms | 47.8 ms | 23.8 ms | 247.4 ms | 41.7 ms | **4.5 ms** |
| status: 100 edited | 160.0 ms | 46.6 ms | 23.7 ms | 259.2 ms | 49.4 ms | **4.8 ms** |
| status: cold | 167.2 ms | 752.8 ms | 45.6 ms | 252.7 ms | 821.0 ms | **4.8 ms** |
| diff: clean | 77.8 ms | 32.4 ms | 20.7 ms | 237.5 ms | 36.1 ms | **2.9 ms** |
| diff: 100 edited | 93.7 ms | 49.8 ms | **36.9 ms** | 267.7 ms | 59.5 ms | 37.4 ms |
| diff: cold | 79.0 ms | 694.1 ms | 43.1 ms | 250.6 ms | 833.3 ms | **3.0 ms** |

| Operation | git (single checkout) | git (tuned) | jj | vepo |
|---|---:|---:|---:|---:|
| history: log of a directory | 7.7 ms | **4.5 ms** | 131.93 s | n/a |
| history: log -1 of a file | 7.6 ms | **3.5 ms** | 1.07 s | n/a |
| history: blame of a large file | **56.3 ms** | 101.1 ms | 1.72 s | n/a |
| record: 10 edited files | 199.8 ms | **142.6 ms** | 682.2 ms | 152.9 ms |

| Operation | git (single checkout) | git worktree | vepo slot (git inside) |
|---|---:|---:|---:|
| in a Slot, git status: clean | 181.3 ms | **160.8 ms** | 216.4 ms |
| in a Slot, git status: 100 edited | 175.6 ms | **168.9 ms** | 223.7 ms |
| in a Slot, git diff: clean | 84.7 ms | 72.2 ms | **61.3 ms** |
| in a Slot, git diff: 100 edited | 100.6 ms | 92.4 ms | **85.7 ms** |

## chromium (525,234 tracked files)

| Operation | git (single checkout) | git (tuned) | git (tuned, sparse: base/) | jj | vepo |
|---|---:|---:|---:|---:|---:|
| status: clean | 1.47 s | 336.3 ms | 27.1 ms | 2.16 s | **4.3 ms** |
| status: 100 edited | 1.46 s | 323.9 ms | 28.3 ms | 2.15 s | **4.9 ms** |
| status: cold | 1.43 s | 6.75 s | 91.2 ms | 2.19 s | **4.8 ms** |
| diff: clean | 523.0 ms | 114.3 ms | 23.1 ms | 2.17 s | **3.0 ms** |
| diff: 100 edited | 549.8 ms | 122.8 ms | 36.4 ms | 2.13 s | **35.8 ms** |
| diff: cold | 543.7 ms | 6.16 s | 81.0 ms | 2.13 s | **2.9 ms** |

| Operation | git (single checkout) | git (tuned) | jj | vepo |
|---|---:|---:|---:|---:|
| history: log of a directory | 19.3 ms | **5.1 ms** | 1.60 s | n/a |
| history: log -1 of a file | 18.3 ms | **3.1 ms** | 1.63 s | n/a |
| history: blame of a large file | **192.8 ms** | 262.7 ms | 2.10 s | n/a |
| record: 10 edited files | 1.42 s | **571.5 ms** | 6.91 s | 3.02 s |

`everyday-slot` did not run: /home/claude/vepo/target/release/vepo slot create everyday (cwd=/home/claude/bench-out/run-chromium/work/chromium/slot-vepo/chromium) rc=1 Error: timed out waiting for lease daemon on `everyday`
