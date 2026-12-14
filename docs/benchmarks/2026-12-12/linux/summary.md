| Operation | Repo | Git, one checkout | Fastest alternative | vepo | vepo vs fastest alternative |
|---|---|---:|---:|---:|---:|
| Start a line of work and record one edit | linux | 84.2 ms | 84.2 ms (git (single checkout)) | 36.8 ms (vepo) | **2.3× faster** |
| Start a line of work and record one edit | requests | 3.9 ms | 3.9 ms (git (single checkout)) | 3.0 ms (vepo) | **1.3× faster** |
| Start a line of work and record one edit | vue | 3.5 ms | 3.5 ms (git (single checkout)) | 2.6 ms (vepo) | **1.3× faster** |
| Switch to line A, test, switch to line B, test | requests | 224.1 ms | 224.1 ms (git (single checkout)) | 222.9 ms (vepo slot (already open)) | 1.01× (tie) |
| Switch to line A, test, switch to line B, test | vue | 2.77 s | 2.77 s (git (single checkout)) | 2.74 s (vepo slot (already open)) | 1.01× (tie) |
| Open 1 runnable directory | linux | — | 6.85 s (git worktree) | 1.98 s (vepo slot (cold pool)) | **3.5× faster** |
| Open 1 runnable directory | requests | — | 12.5 ms (git worktree) | 7.8 ms (vepo slot (cold pool)) | **1.6× faster** |
| Open 1 runnable directory | vue | — | 404.5 ms (Worktrunk) | 41.6 ms (vepo slot (cold pool)) | **9.7× faster** |
| Open 4 runnable directories | linux | — | 58.12 s (git worktree) | 11.84 s (vepo slot (cold pool)) | **4.9× faster** |
| Open 4 runnable directories | requests | — | 46.7 ms (git worktree) | 30.2 ms (vepo slot (cold pool)) | **1.5× faster** |
| Open 4 runnable directories | vue | — | 1.90 s (Worktrunk) | 168.5 ms (vepo slot (cold pool)) | **11.3× faster** |
| Open 16 runnable directories | requests | — | 197.2 ms (git worktree) | 162.8 ms (vepo slot (cold pool)) | **1.2× faster** |
| Open 16 runnable directories | vue | — | 8.36 s (Worktrunk) | 623.4 ms (vepo slot (cold pool)) | **13.4× faster** |
| Edit, then run the tests | requests | 112.5 ms | 112.5 ms (git (single checkout)) | 108.1 ms (vepo slot (already open)) | 1.04× (tie) |
| Edit, then run the tests | vue | 1.63 s | 1.63 s (git (single checkout)) | 1.66 s (vepo slot (already open)) | 0.98× (tie) |
| Search (literal) | linux | — | 575.6 ms (git grep) | 322.5 ms (vepo grep (cold index)) | **1.8× faster** |
| Search (literal) | requests | — | 1.3 ms (git grep) | 2.2 ms (vepo grep (cold index)) | 1.7× slower |
| Search (literal) | vue | — | 1.9 ms (git grep) | 3.7 ms (vepo grep (cold index)) | 1.9× slower |
| Search (regex) | linux | — | 748.2 ms (ripgrep) | 1.08 s (vepo grep (cold index)) | 1.4× slower |
| Search (regex) | requests | — | 6.0 ms (ripgrep) | 2.5 ms (vepo grep (cold index)) | **2.4× faster** |
| Search (regex) | vue | — | 7.6 ms (ripgrep) | 3.9 ms (vepo grep (cold index)) | **2.0× faster** |
| Combine two lines of work | linux | — | 2.0 ms (git merge-tree (no checkout)) | 3.1 ms (vepo compose) | 1.6× slower |
| Combine two lines of work into a named result | linux | — | 2.8 ms (git merge-tree + commit-tree + branch) | 3.1 ms (vepo compose) | 1.1× slower |
| Combine two lines of work | requests | — | 1.4 ms (git merge-tree (no checkout)) | 1.6 ms (vepo compose) | 1.2× slower |
| Combine two lines of work into a named result | requests | — | 2.4 ms (git merge-tree + commit-tree + branch) | 1.6 ms (vepo compose) | **1.4× faster** |
| Combine two lines of work | vue | — | 1.2 ms (git merge-tree (no checkout)) | 1.9 ms (vepo compose) | 1.6× slower |
| Combine two lines of work into a named result | vue | — | 2.5 ms (git merge-tree + commit-tree + branch) | 1.9 ms (vepo compose) | **1.3× faster** |
| Land one line of work on main | linux | — | 139.5 ms (git switch + merge --ff-only) | 73.7 ms (vepo land) | **1.9× faster** |
| Land one line of work on main | requests | — | 2.8 ms (git switch + merge --ff-only) | 3.5 ms (vepo land) | 1.2× slower |
| Land one line of work on main | vue | — | 8.2 ms (git switch + merge --ff-only) | 6.0 ms (vepo land) | **1.4× faster** |
