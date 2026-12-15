| Operation | Repo | Git, one checkout | Fastest alternative | vepo | vepo vs fastest alternative |
|---|---|---:|---:|---:|---:|
| Start a line of work and record one edit | linux | 127.5 ms | 127.5 ms (git (single checkout)) | 8.1 ms (vepo) | **15.7× faster** |
| Start a line of work and record one edit | requests | 8.1 ms | 8.1 ms (git (single checkout)) | 8.7 ms (vepo) | 1.1× slower |
| Start a line of work and record one edit | vue | 9.2 ms | 9.2 ms (git (single checkout)) | 7.9 ms (vepo) | **1.2× faster** |
| Switch to line A, test, switch to line B, test | requests | 473.8 ms | 453.4 ms (git worktree (already open)) | 464.9 ms (vepo slot (already open)) | 0.98× (tie) |
| Switch to line A, test, switch to line B, test | vue | 3.96 s | 3.86 s (git worktree (already open)) | 3.84 s (vepo run) | 1.01× (tie) |
| Open 1 runnable directory | linux | — | 378.4 ms (git worktree (sparse: lib/)) | 3.4 ms (vepo new (no directory)) | **110.0× faster** |
| Open 1 runnable directory | requests | — | 19.1 ms (git worktree) | 3.1 ms (vepo new (no directory)) | **6.1× faster** |
| Open 1 runnable directory | vue | — | 498.1 ms (Worktrunk) | 3.0 ms (vepo new (no directory)) | **167.7× faster** |
| Open 4 runnable directories | linux | — | 801.2 ms (git worktree (sparse: lib/)) | 14.5 ms (vepo new (no directory)) | **55.3× faster** |
| Open 4 runnable directories | requests | — | 71.7 ms (git worktree) | 12.4 ms (vepo new (no directory)) | **5.8× faster** |
| Open 4 runnable directories | vue | — | 2.49 s (Worktrunk) | 14.4 ms (vepo new (no directory)) | **173.1× faster** |
| Open 16 runnable directories | requests | — | 309.5 ms (git worktree) | 50.8 ms (vepo new (no directory)) | **6.1× faster** |
| Open 16 runnable directories | vue | — | 1.17 s (clove) | 53.4 ms (vepo new (no directory)) | **22.0× faster** |
| Edit, then run the tests | requests | 225.6 ms | 225.6 ms (git (single checkout)) | 230.8 ms (vepo slot (already open)) | 0.98× (tie) |
| Edit, then run the tests | vue | 1.87 s | 1.87 s (git (single checkout)) | 1.84 s (vepo slot (already open)) | 1.02× (tie) |
| Search (literal) | linux | — | 449.3 ms (ripgrep) | 83.6 ms (vepo grep (warm index)) | **5.4× faster** |
| Search (literal) | requests | — | 4.2 ms (git grep) | 4.3 ms (vepo grep (warm index)) | 0.97× (tie) |
| Search (literal) | vue | — | 6.4 ms (git grep) | 5.2 ms (vepo grep (warm index)) | **1.2× faster** |
| Search (regex) | linux | — | 440.1 ms (ripgrep) | 181.3 ms (vepo grep (warm index)) | **2.4× faster** |
| Search (regex) | requests | — | 6.2 ms (ripgrep) | 4.7 ms (vepo grep (warm index)) | **1.3× faster** |
| Search (regex) | vue | — | 8.8 ms (ripgrep) | 9.7 ms (vepo grep (warm index)) | 1.1× slower |
| Combine two lines of work | linux | — | 3.2 ms (git merge-tree (no checkout)) | 5.9 ms (vepo compose) | 1.8× slower |
| Combine two lines of work into a named result | linux | — | 6.9 ms (git merge-tree + commit-tree + branch) | 5.9 ms (vepo compose) | **1.2× faster** |
| Combine two lines of work | requests | — | 2.9 ms (git merge-tree (no checkout)) | 3.6 ms (vepo compose) | 1.2× slower |
| Combine two lines of work into a named result | requests | — | 6.3 ms (git merge-tree + commit-tree + branch) | 3.6 ms (vepo compose) | **1.8× faster** |
| Combine two lines of work | vue | — | 2.5 ms (git merge-tree (no checkout)) | 3.4 ms (vepo compose) | 1.4× slower |
| Combine two lines of work into a named result | vue | — | 6.0 ms (git merge-tree + commit-tree + branch) | 3.4 ms (vepo compose) | **1.8× faster** |
| Land one line of work on main | linux | — | 273.1 ms (git switch + merge --ff-only) | 133.8 ms (vepo land) | **2.0× faster** |
| Land one line of work on main | requests | — | 8.2 ms (git switch + merge --ff-only) | 8.9 ms (vepo land) | 1.1× slower |
| Land one line of work on main | vue | — | 10.5 ms (git switch + merge --ff-only) | 9.9 ms (vepo land) | **1.1× faster** |
| Switch between lines with different lockfiles and test | vue | 5.03 s | 4.08 s (git worktree (already open)) | 3.98 s (vepo slot (already open)) | 1.02× (tie) |
