| Operation | Repo | Git, one checkout | Fastest alternative | vepo | vepo vs fastest alternative |
|---|---|---:|---:|---:|---:|
| Start a line of work and record one edit | linux | 273.2 ms | 273.2 ms (git (single checkout)) | 24.4 ms (vepo) | **11.2× faster** |
| Open 1 runnable directory | linux | — | 626.5 ms (git worktree (sparse: lib/)) | 8.4 ms (vepo new (no directory)) | **74.2× faster** |
| Open 1 runnable directory | vue | — | 1.89 s (git worktree) | 9.2 ms (vepo new (no directory)) | **203.9× faster** |
| Open 4 runnable directories | linux | — | 1.57 s (git worktree (sparse: lib/)) | 37.7 ms (vepo new (no directory)) | **41.8× faster** |
| Open 4 runnable directories | vue | — | 7.26 s (git worktree) | 34.0 ms (vepo new (no directory)) | **213.4× faster** |
| Open 16 runnable directories | vue | — | 29.41 s (git worktree) | 161.9 ms (vepo new (no directory)) | **181.7× faster** |
| Search (literal) | linux | — | 2.50 s (ripgrep) | 55.0 ms (vepo grep (warm index)) | **45.4× faster** |
| Search (regex) | linux | — | 2.50 s (ripgrep) | 94.8 ms (vepo grep (warm index)) | **26.4× faster** |
