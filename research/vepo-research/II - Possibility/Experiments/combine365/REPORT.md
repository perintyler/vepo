# Simultaneous cycle obstructions

Private 89d9984003a9b8cf4e9b18d53b825a21eb918e51556191f9e4b1d30270e7600e. Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b to d6036f206787580a4b0f6d8548b43e1579589ecf. From Slot set E here and run bash "$E/replay.sh" CACHE for obligations11. Passed.

For each arc x→y on a cycle, take a clause with literals −x and y and outside guards. If guards stay false every cycle vertex agrees at all times. Switching all vertices together is impossible across more than two files. If all guards are false at each end, at least one must change temporarily. Count disjoint sets once each, even when cycle vertices overlap as Sol observed. These are additional lower bounds on [reconfiguration](https://arxiv.org/abs/1404.3801) with reversals.

Main.log order corresponds to masks selecting cycles (1608,1787,1651) and (1550,1616,1649,1426). Each pair line gives hexadecimal original switch masks with bit i for switch i. All successful pairs were checked against original staged clauses. Z3 c6a2d7cf5387b5c8352699952a3d9527351aeddc8df30284ab7fad0afde62a70 proposed models in 14 queries with 202796 cumulative units. Unit propagation charged 38320 literal visits.

For mask three, both cycles have all outside guards false at both endpoints. Gate364 also forces temporary changes to 205,206,211,217 and 1240, disjoint from both mutually disjoint guard pools. The single pair therefore needs at least seven temporary switches. Mask two gives another seven, with six forced and one pool. Combining both disjoint pools with the seven necessary individual switches across gate364 gives nine for any universal list. The nine prediction for a single pair remains unverified. No bound uses solver failure. Next exploit incompatible assignment contexts to sharpen the upper bound.

Evidence 07d2623fa6f45829a89c29d62b756bc201a008884cf5f3cdfa6ea986960a672d.
