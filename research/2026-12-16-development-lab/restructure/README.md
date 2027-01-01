# How early can 26 land on its own?

**Move 26 immediately after 8. Review 15 and 16 together and squash them into one landing.** Everything else can land individually. This is the earliest plan in a constructed stack of 30 changes when the other changes keep their relative order, 26 must stand alone and each landing can contain at most two changes. Those are trial assumptions.

Change 26 switches receipts from decimal dollars to integer cents. Trying it just after 4 works, and the final state passes. But 6 launches a mail reader that expects dollars until 8 adds cents support. With 26 already present, neither 6 nor 7 can end a landing. Jumping from 5 to 8 needs three changes. A second gap appears when 15 enables replay before 16 updates its reader.

| Maximum changes per landing | Earliest predecessor of 26 | Required groups in that plan |
| --- | --- | --- |
| 1 | 16 | None |
| 2 | 8 | 15+16 |
| 3 | 4 | 6+7+8 and 15+16 |

**Counterexample to treating the groups as intrinsic dependencies.** Change 7 upgrades the kiosk. Moving it before 6 lets 26 land after 4 under the two-change limit, with 6+8 and 15+16 together. The trial replays this alternative separately.

## How to use the result

A direct replay of one proposed order suffices to catch its bad cuts. To compare *all* earlier insertions, remove the target and grade prefixes of the remaining order both with and without it. For target 26 we need 26 grades without it (including the empty state) and 30 with it. Only 25 of these 56 states are outside the original stack and base. Each grade here checks four serialized amounts against every active reader.

Scan forward from the base without 26 and backward from the tip with 26. Keep each passing cut until a gap exceeds the limit. No partition can cross that gap, and adding a passing cut can only shorten a batch. A standalone 26 fits wherever both scans reached the same number of other changes. This gives every legal position in linear scans. The planner treats missing grades as unusable. A second optimistic scan identifies where more evidence might matter. Withholding just the grade after 8 plus 26 shifts the proven earliest predecessor to 9. Recheck that one state before giving up on 8.

The grades apply only to this in-memory fixture. Each edit adds one independent setting. Reusing a grade requires identical behavior for every route to that state. Conflicting patches, stateful migrations, mixed deployments or tests dependent on history need separate evidence. A grouped landing assumes no intermediate deployment. Passing these checks does not authorize a merge.

## Reproduce

Run from this directory with Python 3.10+ and assertions enabled.

```sh
python3 -B trial.py
python3 -B oracle.py
```

[evidence.txt](evidence.txt) records all grades and replays. [oracle.py](oracle.py) independently enumerates four-change permutations and partitions for all targets, caps 1–3 and every pass/fail/unknown assignment on relevant states. All 58,320 comparisons agreed on feasible positions and the finest partition at the earliest one.
