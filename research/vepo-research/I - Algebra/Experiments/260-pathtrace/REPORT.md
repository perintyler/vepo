# Executable witnesses from shared timing queries

PATHTRACE combines REMAP's real support product with OFFSETS's [max-plus](https://repository.tudelft.nl/record/uuid%3A1add64d4-0dfc-4b5d-9db0-2d4be33dfeb3) demand substitution. The call plan(parents,masks,weights,target,labels) returns one original vertex route for every optimal work-span pair together with operation counts. The optional label mapping is independently checked for order preservation. The compiler enforces real file-union coverage before scheduling. Every edge's weight and original transaction remain external inputs.

## One witness per breakpoint

For each normalized residual keep a decreasing staircase. Each step holds a work threshold, a value and an immutable path pointer. Pull back through an incoming job as before. Add its duration to predecessor thresholds, choosing the lowest value at each resulting threshold. Scan thresholds in order and retain strict improvements only. Link each retained step to the predecessor witness that supplied it.

Induction gives a feasible minimizing prefix at every retained step and on its whole plateau. Translation and restoration of a constant floor are monotone, so the selected witness still minimizes the caller's expression. When a floor coalesces steps, retain the earliest threshold on the plateau. If no terms survive clipping, use a precomputed cheapest route to that vertex. The final call traces one linked list per answer, removes the terminal job and decodes the unique original path. No feasible complete routes means no answers. The same size caps and Python recursion limitation as OFFSETS remain.

Sol trace260_review checked this argument and warned that even retaining counts of all residual minimizers would lose ties. At fixed work a caller restoring a floor of ten can make residual outputs six and nine equally good. To recover every optimal route one needs to count all residual outputs up to a caller-specific threshold.

## Evidence

Run python3.13 -B -m unittest test_pathtrace. On 18,992 OPSPAN support queries with 58,010 enumerated paths both real and synthetic variants returned exactly the nondominated pairs. Each decoded witness belonged to the enumerated path set and matched the target support and costs.

On d6036f206787580a4b0f6d8548b43e1579589ecf none of the 11 known witnesses or costs is needed as an input. All four encodings produced the same eleven values and chose the same path for each value. Replaying all 44 paths through git_replay.Index.serial and the typed plan composer gave the exact predicted costs, the original final files and the same guarded partial transaction as first parent.

| Scheduling representation | Unique queries | Edge visits | Retained offset terms | Incoming curve steps | Cache hits |
| --- | ---: | ---: | ---: | ---: | ---: |
| Real 432 | 18142 | 24540 | 369408 | 244366 | 6392 |
| Selected 67 | 16364 | 22044 | 234602 | 216639 | 5674 |
| Synthetic 19 | 22300 | 30795 | 178504 | 254296 | 8489 |
| Extended 19 | 9682 | 12907 | 84593 | 123697 | 3221 |

The extended representation saved 11,633 edge visits and 284,815 retained terms relative to the real-file solver. The other minimum-alphabet representation increased visits. Counts exclude label compilation, order verification, sorting and replay. They cannot establish an end-to-end speedup. Incoming steps count predecessor rows once per transfer and differ from OFFSETS's two-input merge counter.

Next pull exact work and height ceilings through the graph to recover the full sets of optimal paths, including histories that tie only after clipping.

Sun Dec 20 02:56:37 UTC 2026 parent 4f8fb6430d4d128af7c3297be1d54d41c75dc7d9e19f4f742d9e9b80d0f08d69 new d03e4ceb5da893cb1cc0159a81c39b21257708b10f8e2484bff430dcb9b78d23 op 3546. Clean CLI MCP 2bb27f6. Verified 703 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 728 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol trace260_review confirmed witness feasibility and loss of counts. panel.py compares to values from 248-conditional/panel.txt. Next all tied histories and edge marginals.

Evidence manifest SHA-256 ddda04f148e251307f28bfb6111f43b3f7a9bb993e4b44dd9983a21dd26599ea.
