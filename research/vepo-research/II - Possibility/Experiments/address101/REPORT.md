# Consecutive addresses for optimal dictionaries

Each of the five optimal dictionaries in portable100 admits direct lookup and inverse lookup by a consecutive integer without walking earlier entries. For 021 use 2366 reachable primary index nodes including terminals, plus 85 for the extra cells. For 402,513,604,615 the primary node counts are 39,54,818,463. These are final label index sizes. Actual compilation on 021 used 14965 nodes and 31540 Apply entries including intermediates and reach. Neither counts source parsing or the previous proof search.

Let A_j be the predicate that main reads digit j. Build the ordered decision diagram for the conjunction of implications x_j implies A_j(x). The unique zero completion of every trace satisfies this predicate. Every input in that trace's fiber agrees on all its read bits, so no second satisfying completion exists. Count suffix assignments recursively, multiplying by two for every skipped variable. At each digit compare the desired index to the zero branch count and subtract it on the one branch. Sum these same counts when inverting. Compare [configuration counting and sampling](https://link.springer.com/article/10.1007/s10664-022-10265-9). The index orders trace labels with digit 1 first. Sol address101 showed that completing the actual representatives can reverse this order even for a trace reading just the second bit.

Decode a primary label by applying the linear and conditional completion from portable100. On 021 append labels for equality cells of slice98 using the same zero-completion formula restricted to the base digits read by main under C, conjoined with C and the equality guard. Append a low address bit for 104 and set 133 one. Choose 121 to make triple parity disagree with the completion. F is zero in these added rows. The appendices cover precisely the two additional patterns in each equality cell. Inversion tries the primary zero label, then the equality label and 104, confirming the complete row before accepting.

All five counts agree with the checked certificates. 784 sampled round trips including boundary addresses and 129 dedicated added-address probes on 021 (seed 10101). 240 tiny graphs, 5590 direct label pairs, 32 additional sampled rows on all three exceptional roots checked against primary counterparts (seed 10102). 3220219 charged edge upper bound for test.py including direct checks, plus construction of the final index. This uses frozen moment88 graphs and whole87 bags' read masks. No claim of physical runtime or buildability.

Private 741f09f6b55e58678d97dc89de4883421407960f1699ef3709d1578fc02e5837. Evidence 7a26efb64da8838ede0ed66629ce0ff8ac52f6e74049582f7d7ace13027857d4. CPython 3.13.12. From Slot bash "$E/replay.sh" for address101. Stages exercised and wrapper syntax checked.

    021 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b d6036f206787580a4b0f6d8548b43e1579589ecf
    604 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
    513 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    615 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    402 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b

Next route an arbitrary source and lookup directly to a covering address by solving for spare digits.
