# Three waves strictly improve on two

Saved 4a266aec0fa7c56cdc20fdff2ed739153f62ca624b816702e48a7c70f8e648c4, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence a0020a12506edfc264deece651cbe20be992714a660a39c01ef19235efb2fefb.

On eight additions a..h report empty, ab, acd, defg, abefh, acdfgh, bcdefgh. At most five reports are wrong. The only nested interior pairs of valid ranks are A=(2,5), B=(3,6), C=(4,7). Exactly one pair matches. The differences between successive matched sets including endpoints give free blocks, with 72,72,144 orders respectively.

All five mismatches are necessary on every transcript by F651 swaps. Simultaneous work is seven. To attain five in two waves the first nonempty batch could contain only rank 1, the sole universal mismatch. If a is first, both A and B survive. Their remaining required reads cover all six. Six total suffice by reading rank 4 first. As Sol observed its set contains both a,b for A, a alone of these two for B, and neither for C. Finish with remaining mismatches.

In three waves read rank 1. If a, read rank 4 to separate A,B. If d, read rank 2 to separate B,C by whether the other addition is in ac or efg. All other first answers already identify the pair. Read every remaining mismatch. Thus costs are exactly 7,6,5. These gaps add across separated copies by F653.

Python3.13.12 -B offline.py, 1343232 inclusive units. Enumerated 40320 orders, evaluated all 128 first batches by grouping replies and counting variable remaining ranks. Of these 52 attain work six, 76 need seven. Also checked a three-wave variant querying all current forced mismatches at wave two. This uses three waves in a different observation model from the [two-round comparison setting](https://arxiv.org/pdf/1603.04941) of Braverman, Mao and Weinberg. No limit on wave width.

Next seek arbitrarily many strict wave improvements on a path of conflicting reports.
