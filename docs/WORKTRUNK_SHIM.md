# Worktrunk (`wt`) Compatibility Shim (`scripts/vepo-wt`)

For teams already accustomed to [Worktrunk](https://worktrunk.dev/) muscle memory, `scripts/vepo-wt` maps the core `wt` workflow directly onto `vepo`:

| Worktrunk (`wt`) | `vepo-wt` equivalent | Underlying `vepo` primitive |
|---|---|---|
| `wt switch -c <feat>` | `vepo-wt switch -c <feat>` | `vepo new <feat>` |
| `wt switch -x claude -c <feat> -- <args>` | `vepo-wt switch -x claude -c <feat> -- <args>` | `vepo new <feat> && vepo run <feat> -- claude <args>` |
| `wt list` | `vepo-wt list` | `vepo status` (includes live Conflict Radar) |
| `wt merge <feat>` | `vepo-wt merge <feat>` | `vepo rebase <feat> --onto HEAD && vepo land <feat> --delete` |
| `wt remove <feat>` | `vepo-wt remove <feat>` | `vepo drop <feat>` |

Set `VEPO_BIN=/path/to/vepo` if `vepo` is not on `$PATH`.
