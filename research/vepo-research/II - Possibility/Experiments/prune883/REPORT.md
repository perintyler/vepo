# Descending reachability removes one buffered refusal

Private 9526453baa54d3908a39f6b4a05af8c2f45dc297fa404e8672c3116ed0e7f58d. width882 6910c510e848ea586098cb2c7a26753211d1d342a4a708c1d00daeecc3bd879b. Same buffered inputs, direct and verified bash "$E/replay.sh". Compare [symbolic model checking](https://www.cs.cmu.edu/~emc/papers/Conference%20Papers/symbolic%20model%20checking%2010%20%20states%20and%20beyond.pdf). Start with the ordered local validity function obtained by branching on variables and memoizing the surviving unsatisfied clause mask and next level. A clause fails when still present at its final level after assignment.

For current set S remove all nonempty moving masks with no strict predecessor in S at the same exterior and within the batch budget. Zero survives. Reachable states survive induction. At the fixed point every nonzero survivor has a smaller survivor, which leads to zero. At most one pass per moving bit before convergence since a chain has bounded length. Compute orphan suffixes in each child. At a high target bit, subtract the upward image of the low child with reduced budget, fusing the difference into the recursion. At a skipped bit both cofactors agree, so high cannot be orphan if the bit is affordable. As Sol notes, skipping this test would miss a legal strict move. After the first paid deletion further moves are optional.

All 46080 tiny masks agree against explicit reachability, including after clause extraction. The two completed control cases agree on root counts with rising BDDs. 8→0 at conditioned lower bound 13 passes both directions in both orders and gives just one extra exclusion. At most 4061 allocated nodes per leg. 16→8 DFS constructs static validity where all width882 variants refused, including 64937754518424687360 local assignments forward. It reaches 500k cumulative memo entries during pruning after 7 and 6 productive passes, staying below 41k nodes. This local count includes four exterior bits. Next alter structural variable order and reduce unnecessary difference calls, then address global ranks and actual sources.

 by offset

    0 d6036f206787580a4b0f6d8548b43e1579589ecf
    8 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94
    16 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
    24 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    32 1837df17cdfa2d216028bc45863d659facb10549
    48 d6a66552d3a40af452bba197cec284890bd8ccb9
    64 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99
    80 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857


Evidence aecbd3094907802aba8cd81d97481ea116b0749130a85f90c7c187a71a45330a.
