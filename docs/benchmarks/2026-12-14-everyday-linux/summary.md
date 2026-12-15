| Operation | Repo | Git, one checkout | Fastest alternative | vepo | vepo vs fastest alternative |
|---|---|---:|---:|---:|---:|
| status: clean | chromium | 1.47 s | 27.1 ms (git (tuned, sparse: base/)) | 4.3 ms (vepo) | **6.2× faster** |
| status: clean | linux | 167.7 ms | 23.8 ms (git (tuned, sparse: lib/)) | 4.5 ms (vepo) | **5.3× faster** |
| status: clean | vue | 3.3 ms | 3.3 ms (git (single checkout)) | 4.4 ms (vepo) | 1.3× slower |
| status: 100 edited | chromium | 1.46 s | 28.3 ms (git (tuned, sparse: base/)) | 4.9 ms (vepo) | **5.7× faster** |
| status: 100 edited | linux | 160.0 ms | 23.7 ms (git (tuned, sparse: lib/)) | 4.8 ms (vepo) | **5.0× faster** |
| status: 100 edited | vue | 3.4 ms | 3.4 ms (git (single checkout)) | 4.8 ms (vepo) | 1.4× slower |
| status: cold | chromium | 1.43 s | 91.2 ms (git (tuned, sparse: base/)) | 4.8 ms (vepo) | **19.0× faster** |
| status: cold | linux | 167.2 ms | 45.6 ms (git (tuned, sparse: lib/)) | 4.8 ms (vepo) | **9.5× faster** |
| status: cold | vue | 3.5 ms | 3.5 ms (git (single checkout)) | 4.6 ms (vepo) | 1.3× slower |
| diff: clean | chromium | 523.0 ms | 23.1 ms (git (tuned, sparse: base/)) | 3.0 ms (vepo) | **7.6× faster** |
| diff: clean | linux | 77.8 ms | 20.7 ms (git (tuned, sparse: lib/)) | 2.9 ms (vepo) | **7.2× faster** |
| diff: clean | vue | 2.2 ms | 2.2 ms (git (single checkout)) | 2.9 ms (vepo) | 1.3× slower |
| diff: 100 edited | chromium | 549.8 ms | 36.4 ms (git (tuned, sparse: base/)) | 35.8 ms (vepo) | 1.02× (tie) |
| diff: 100 edited | linux | 93.7 ms | 36.9 ms (git (tuned, sparse: lib/)) | 37.4 ms (vepo) | 0.99× (tie) |
| diff: 100 edited | vue | 14.5 ms | 14.5 ms (git (single checkout)) | 25.3 ms (vepo) | 1.7× slower |
| diff: cold | chromium | 543.7 ms | 81.0 ms (git (tuned, sparse: base/)) | 2.9 ms (vepo) | **28.1× faster** |
| diff: cold | linux | 79.0 ms | 43.1 ms (git (tuned, sparse: lib/)) | 3.0 ms (vepo) | **14.6× faster** |
| diff: cold | vue | 2.3 ms | 2.3 ms (git (single checkout)) | 3.1 ms (vepo) | 1.4× slower |
| record: 10 edited files | chromium | 1.42 s | 571.5 ms (git (tuned)) | 3.02 s (vepo) | 5.3× slower |
| record: 10 edited files | linux | 199.8 ms | 142.6 ms (git (tuned)) | 152.9 ms (vepo) | 1.1× slower |
| record: 10 edited files | vue | 9.8 ms | 9.8 ms (git (single checkout)) | 26.6 ms (vepo) | 2.7× slower |
| in a Slot, git status: clean | linux | 181.3 ms | 160.8 ms (git worktree) | 216.4 ms (vepo slot (git inside)) | 1.3× slower |
| in a Slot, git status: clean | vue | 3.4 ms | 3.4 ms (git (single checkout)) | 4.3 ms (vepo slot (git inside)) | 1.3× slower |
| in a Slot, git status: 100 edited | linux | 175.6 ms | 168.9 ms (git worktree) | 223.7 ms (vepo slot (git inside)) | 1.3× slower |
| in a Slot, git status: 100 edited | vue | 3.5 ms | 3.5 ms (git (single checkout)) | 4.2 ms (vepo slot (git inside)) | 1.2× slower |
| in a Slot, git diff: clean | linux | 84.7 ms | 72.2 ms (git worktree) | 61.3 ms (vepo slot (git inside)) | **1.2× faster** |
| in a Slot, git diff: clean | vue | 2.2 ms | 2.2 ms (git (single checkout)) | 2.2 ms (vepo slot (git inside)) | 1.03× (tie) |
| in a Slot, git diff: 100 edited | linux | 100.6 ms | 92.4 ms (git worktree) | 85.7 ms (vepo slot (git inside)) | **1.1× faster** |
| in a Slot, git diff: 100 edited | vue | 14.3 ms | 14.0 ms (git worktree) | 16.4 ms (vepo slot (git inside)) | 1.2× slower |
