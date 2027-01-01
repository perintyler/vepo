# Free reinsertions fail to reduce the peak

Private 1c393920946eb716d5039173fb21feab305dac1d94382dc491449bf7f47c5108. Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b to d6036f206787580a4b0f6d8548b43e1579589ecf. From Slot set E here and run bash "$E/replay.sh" "$cache" with obligations11 SHA-addressed source cache. Verified replay.

Start with grid431 on the proof426 switches. Optimize an entire suffix over the product of an ordered chain of fixed toggles and an unordered Boolean cube of r free toggles. Each (i,S) has predecessors decrementing i or dropping one bit. Cost is determined by chain index and mask. Sweep chain rows, subtract old and add new costs of the one affected length for each local free mask. Minimize additive histogram exactly as grid431. Store one direction byte per state. At d=140 and r=8 this covers 140!/132! placements in 34048 cells. Unlike a uniform global search this does require an incumbent prefix and a fixed remaining order. Sol confirmed recurrence. Related to exact subproblem [reconfiguration](https://arxiv.org/abs/1404.3801).

Seed 436. Forty cycles, each frees eight of the six-byte changes in last 140, eight arbitrary in last 75 allowed throughout last 140, eight arbitrary of last 140, then six arbitrary of all 642. Tiny oracle 2879 permutations. Direct re-evaluation of full winner matches every histogram digit. Total 5820003 cells including replay grids, 26918400 cube-chain edges, 103691 cached masks, 10032530 term visits, plus envelope428 comparator. No timing.

Peak remains 809 across all 160 trials. Lower regrets moved, diagonal peak 235399/321. Worst at 605,610,609,598,591. No certificate of local optimality across all possible free sets. Next try entire lengths with a sparse suffix search.

Evidence 23a0e99487ba488a9419cea4d311061c292513ced268bd3ae7da7455121fabb5.
