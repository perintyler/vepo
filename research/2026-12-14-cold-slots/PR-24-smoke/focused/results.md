Focused Slot comparison (excludes full worktrees, Worktrunk and jj).

### vue: open 1

| Tool | Median | p25–p75 | n | Result |
|---|---:|---:|---:|---|
| clove | 256.2 ms (25.4× best) | 198.5–313.9 | 2 | ok |
| vepo slot (cold pool) | 268.7 ms (26.7× best) | 252.4–285.0 | 2 | ok |
| vepo slot (warm pool) | 141.3 ms (14.0× best) | 139.7–142.9 | 2 | ok |
| vepo slot (lazy trial, cold) | 330.4 ms (32.8× best) | 290.4–370.5 | 2 | ok |
| vepo new (no directory) | 10.1 ms | 8.8–11.3 | 2 | ok |

### vue: start+edit

| Tool | Median | p25–p75 | n | Result |
|---|---:|---:|---:|---|
| git (single checkout) | 81.6 ms (1.6× best) | 79.4–83.8 | 2 | ok |
| clove | 360.6 ms (7.2× best) | 292.4–428.9 | 2 | ok |
| vepo | 50.3 ms | 40.8–59.8 | 2 | ok |
