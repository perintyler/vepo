# A waypoint requiring at least 38 batches

Private 477844cc0b52709fc751147f72e3415e33577d230b54ea94af7924b5cc16b9d9, Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b to d6036f206787580a4b0f6d8548b43e1579589ecf. From Slot set E here and run bash "$E/replay.sh". Passed with Z3 SHA-256 c6a2d7cf5387b5c8352699952a3d9527351aeddc8df30284ab7fad0afde62a70.

Path labels with any selected switch must be visited before the waypoint. Labels with an unselected switch must be visited afterwards. With peak eight, sum the two ceilings of these counts divided by eight. The bound is tight with no further constraints. It never exceeds 38 on these 151 labels. Tiny checks covered 9920 assignments. Sol observed the rounding hazard. With sixteen labels, eight mixed and eight all on yields three, but seven mixed, four all on, five all off gives four.

The [linear cardinality search](https://sat.inesc-id.pt/~ruben/papers/martins-rcra13.pdf) tested the 145 labels with more than one representative. Solver reported all mixed impossible, then 144 feasible. This first witness gave only 37. A third query on the ceilings found 139 mixed with 145 required on each side, forcing 38. Cumulative solver resource statistics 318656. The 38 lower bound is independently checked without trusting unsatisfiability. The hexadecimal bitset in main.log indexes true representatives by bit number. Its lift selects 293 switches. All 2826 unreduced clauses hold. This is the exact maximum of the cardinality lower bound. The actual worst shortest peak-eight route is between 38 and 55. Next close the gap with partial label merges.

Evidence 868b9024a68302e097a6e91c5c09d86c643dabc0b3b087d02a0a44f4983d8f17.
