| Operation | Repo | Git, one checkout | Fastest alternative | vepo | vepo vs fastest alternative |
|---|---|---:|---:|---:|---:|
| Start a line of work and record one edit | linux | 530.7 ms | 530.7 ms (git (single checkout)) | 60.6 ms (vepo) | **8.8× faster** |
| Start a line of work and record one edit | requests | 30.3 ms | 30.3 ms (git (single checkout)) | 19.6 ms (vepo) | **1.5× faster** |
| Start a line of work and record one edit | vue | 31.8 ms | 31.8 ms (git (single checkout)) | 18.2 ms (vepo) | **1.7× faster** |
| Switch to line A, test, switch to line B, test | requests | 460.4 ms | 412.9 ms (git worktree (already open)) | 412.7 ms (vepo slot (already open)) | 1.00× (tie) |
| Switch to line A, test, switch to line B, test | vue | 2.63 s | 2.63 s (git worktree (already open)) | 2.58 s (vepo slot (already open)) | 1.02× (tie) |
| Open 1 runnable directory | linux | — | 19.10 s (Worktrunk) | 4.20 s (vepo slot (cold pool)) | **4.5× faster** |
| Open 1 runnable directory | requests | — | 50.8 ms (git worktree) | 48.3 ms (vepo slot (cold pool)) | **1.1× faster** |
| Open 1 runnable directory | vue | — | 2.14 s (git worktree) | 284.8 ms (vepo slot (cold pool)) | **7.5× faster** |
| Open 4 runnable directories | linux | — | 79.84 s (git worktree) | 16.71 s (vepo slot (cold pool)) | **4.8× faster** |
| Open 4 runnable directories | requests | — | 213.3 ms (git worktree) | 179.3 ms (vepo slot (cold pool)) | **1.2× faster** |
| Open 4 runnable directories | vue | — | 7.04 s (git worktree) | 939.0 ms (vepo slot (cold pool)) | **7.5× faster** |
| Open 16 runnable directories | requests | — | 872.4 ms (git worktree) | 775.9 ms (vepo slot (cold pool)) | **1.1× faster** |
| Open 16 runnable directories | vue | — | 27.04 s (git worktree) | 3.78 s (vepo slot (cold pool)) | **7.1× faster** |
| Edit, then run the tests | requests | 212.3 ms | 212.3 ms (git (single checkout)) | 201.3 ms (vepo slot (already open)) | **1.1× faster** |
| Edit, then run the tests | vue | 1.28 s | 1.28 s (git (single checkout)) | 1.27 s (vepo slot (already open)) | 1.01× (tie) |
| Search (literal) | linux | — | 2.55 s (ripgrep) | 1.47 s (vepo grep (cold index)) | **1.7× faster** |
| Search (literal) | requests | — | 14.0 ms (git grep) | 13.9 ms (vepo grep (cold index)) | 1.01× (tie) |
| Search (literal) | vue | — | 15.2 ms (git grep) | 14.3 ms (vepo grep (cold index)) | **1.1× faster** |
| Search (regex) | linux | — | 2.62 s (ripgrep) | 1.47 s (vepo grep (cold index)) | **1.8× faster** |
| Search (regex) | requests | — | 19.5 ms (git grep) | 15.3 ms (vepo grep (cold index)) | **1.3× faster** |
| Search (regex) | vue | — | 25.2 ms (git grep) | 14.9 ms (vepo grep (cold index)) | **1.7× faster** |
| Combine two lines of work | linux | — | 9.5 ms (git merge-tree (no checkout)) | 11.1 ms (vepo compose) | 1.2× slower |
| Combine two lines of work into a named result | linux | — | 32.6 ms (git merge-tree + commit-tree + branch) | 11.1 ms (vepo compose) | **2.9× faster** |
| Combine two lines of work | requests | — | 9.3 ms (git merge-tree (no checkout)) | 11.6 ms (vepo compose) | 1.2× slower |
| Combine two lines of work into a named result | requests | — | 28.4 ms (git merge-tree + commit-tree + branch) | 11.6 ms (vepo compose) | **2.5× faster** |
| Combine two lines of work | vue | — | 10.3 ms (git merge-tree (no checkout)) | 9.2 ms (vepo compose) | **1.1× faster** |
| Combine two lines of work into a named result | vue | — | 28.6 ms (git merge-tree + commit-tree + branch) | 9.2 ms (vepo compose) | **3.1× faster** |
| Land one line of work on main | linux | — | 463.9 ms (git switch + merge --ff-only) | 278.8 ms (vepo land) | **1.7× faster** |
| Land one line of work on main | requests | — | 43.5 ms (git switch + merge --ff-only) | 36.7 ms (vepo land) | **1.2× faster** |
| Land one line of work on main | vue | — | 42.2 ms (git switch + merge --ff-only) | 36.9 ms (vepo land) | **1.1× faster** |
