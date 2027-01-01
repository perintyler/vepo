# A tight p-request strategy across private revisions

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. One stable snapshot with n>0 registered rows and p>0 required paths in every row. Same independent unknown gates and class payloads as cover118. Classes are path-specific. Each ordinary vector query chooses one path and a nonempty set of rows. Count submitted row-path occurrences. Need all singleton reports. Write C_j for the number of distinct classes on path j and C for their sum.

**Theorem.** With the minimum worst-case request budget p the sharp worst-case number of submitted positions is n+C−max_j C_j. Start with a path maximizing C_j on all rows. This establishes every gate and supplies every active class on that path. For each other path send one vector containing one active representative per needed class. A single active row forces p requests. Omitting any row from the first query would permit that row to be the only active one, leaving p independent results to gather with p−1 requests. Thus all rows must participate. With all rows active, at least C−C_j further positions are required after the first n.

The cost proof extends to rectangular multi-path vectors **if** each active target can independently have all paths fail with unknown reports, only its first error is returned and the entire rectangle is charged. The sole omitted active row with all paths failing would still need p later requests. A first rectangle on path set J thus costs n|J|. In an all-healthy input its total including residual work is at least n|J|+C−sum of C_j on J, which is at least the same bound since C_j≤n. Both inputs are needed in this argument. This is not a claim about a service returning all independent errors or a preknown formatter. Sol identified the needed first-error premise.

## Spare request

With two paths x,y, probe x on S, then y on remaining rows plus one representative of each needed y class among active S. Fill still missing x classes on active witnesses. This can cut worst-case work. Sol's example has three rows with distinct x and common y, plus three with common x and distinct y, with distinct classes across groups. With S the first group this uses at most eight positions, optimal on the all-active state. Two requests require ten. On grid119 two requests already achieve ten in the worst case, which two diagonally opposite active rows alone force by the matching certificate. This settles the absolute three-call optimum left open in the review. Enumerating all 256 choices of S over all 256 active sets, the best aggregate for that three-call construction is 2384 positions, versus 2528 with S all. Both have worst-case regret two. No optimal aggregate claim outside that family.

## Physical comparisons

Two runs on the same type of independent synthetic bases and saved additions as grid119, with the clean installed 2bb27f6 binary. Per run 74 snapshots, 2368 target outcomes per policy. Private Git outages, shared file faults, two malformed variants, restoration, and both ordered reports with the first missing path taking precedence. Every report agreed with the independent warm reference and selected fresh controls. See grid119 for restrictions. No historical observation transfer across snapshots.

| policy | submitted positions | requests | parses |
|---|---:|---:|---:|
| proposed | 704 | 146 | 4 |
| skip disabled rows only | 880 | 146 | 4 |
| balanced with repair | 624 | 180 | 4 |
| full singleton vectors | 1184 | 148 | 4 |

Two snapshots had no active row. The proposed policy saves 20% of target-path submissions against the same-call gate-skipping policy, without reducing parse count. Planning uses a trusted class index and linear scans per path. File bytes and internal binding work are not measured here.

Python 3.13.12. Run python3.13 -B run.py "$OUT/new" "$(which vepo)" "$L" "$OUT/payload.json" in a new private home using the bind61 helper L. Repeat independently. audit.py cross-checks both saved payloads and enumerates the partition policies. Full IDs and costs retained. Each fixture used 160 directly launched Vepo processes, 990 syntax requests and 7824 submitted path occurrences including setup controls and validation streams as applicable. All held files restored. Next examine the exact request versus regret tradeoff with homogeneous path classes.
Evidence manifest SHA-256 75859c7fde8a66c3c06d94c26a75fc239dec81284a5d0ba697db8e74df3d51ab.
