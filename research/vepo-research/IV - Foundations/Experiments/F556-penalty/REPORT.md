# A single storage page can save linearly many acquisitions

Saved 70378de89d70d267a8677b21f20114e53df920a2ed4c8eaa97b4283b6ac1ff5a, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 8ea408a03a21c012b0f29df39edd9b5b15b892892441417ac7cd50b7d4d83b51.

In F555 there are b≥3 independent chains each with n=3b−1 paired positions. Flag some same-chain A_i=B_j=1 with i≥j. Partition all raw bits into disjoint pages of capacity b. A deterministic verifier commits each of two inspection waves before answers. Let D be optimal worst page acquisitions with minimum storage 6b−2. Then

    (2b−5)/9 ≤ D − (4b−1) ≤ floor((b−1)/2).

One additional storage page lowers the optimum to 4b−1 by F555, a linear improvement in worst acquisitions. Relative storage overhead tends to zero while relative worst read savings stay bounded away from zero. Counts exclude building the layout and work outside acquisition. The grouping and fixed deadline are additions to the [node query model](https://arxiv.org/pdf/1510.08267).

## Proof

Compactness makes every page full. In each chain after the first purchases, choose independently and uniformly among the three demands of F552. Each can be forced by a safe first transcript. An unqueried bit is private if its opposite was bought and central if both are unqueried. Their probabilities of demand are 1/3 and 2/3 respectively. Initial reads plus expected demanded bits divided by b equal

    4b − 4/3 + 2Z/(3b),

where Z counts doubly purchased diagonals across chains. Indeed a singly touched diagonal contributes 1+1/3, an untouched diagonal contributes twice 2/3, and a doubly purchased diagonal contributes two.

For each unread page, the upgrade over this bit accounting is the average over its bits of the probability that the page is forced but that bit is not demanded. On a page mixing different chain-side pairs every private bit earns at least 2/9 and every central bit at least 1/9 before averaging. Choose a bit of another chain or the opposite side. In the former case use independence and probability at least 1/3. In the latter case the opposite side demand alone suffices. On a homogeneous chain-side page containing any central site, private bits earn 1/3 since the central demand misses them.

Represent each untouched diagonal by its A bit and each singly touched one by its sole unread bit. In each chain, remove from this count whole pages of that chain's A bits and whole pages of its private B bits. Each removes b distinct representatives. Since n=3b−1, at least b−1 diagonals per chain remain, including any double purchases. Repeat with sides reversed. Across the two orientations at least 2b(b−1)−2Z representative occurrences remain. A central bit appears at most once, on a mixed page. A private bit on a mixed page appears at most twice, and on a homogeneous page it can survive only when a central site is also present. The probability upgrades therefore pay at least 1/(9b) per remaining occurrence. Adding gives the claimed lower bound after dropping a nonnegative multiple of Z. Some deterministic first-reply choice realizes at least this expectation. This does not analyze randomized algorithms facing an oblivious workload.

Sol supplied one orientation of the representative argument and the bound (b−4)/9. The two-orientation version amplifies it. F555 gives the upper. Python3.13.12 -B offline.py reproduces first.txt. Presummed 894528 units inclusive. Check event differences and all feasible per-chain status counts through b=13. Inference unknown. Next test whether a third wave universally removes the penalty on this family.
