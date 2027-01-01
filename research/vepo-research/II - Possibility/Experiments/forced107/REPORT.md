# Three addresses are necessary on three fixed dictionaries

On 402,604,615 the minimum over arbitrary routers of the worst number of addresses used for all roots on one source is exactly three. This holds for the particular minimum dictionaries in navigate105. Changing the dictionary remains open. The upper bound is group106. On 513 the same upper bound holds but neither probe set found a lower bound above two. Abstain on exactness there. Observer and frozen whole87/moment88 inputs as in group106.

Each main trace has just one entry. On a source x force that entry y. Every missed root must agree with a second entry on its entire revealed mask, by deterministic replay. Take the union U of these masks. Condition main's read diagrams on U=x restricted to U, testing whether each required bit can ever be read in this cube. A required bit j never read there must equal its linear form on any candidate entry. XOR a subset of the equations so all coordinates outside U cancel. If the result has odd parity on x the second entry is impossible. This is sufficient, and may be incomplete. Compare [conditioning in knowledge compilation](https://arxiv.org/abs/1106.1819). Here it proves an obstruction to collective coverage.

Sol forced107 exposed the risk of using just the current main trace for this test. When main reads a and reads b only if a is set, and fills b with zero otherwise, a query with a zero and b one can still match a root reading b via the all-one entry. Control reproduced. Tiny exhaustive pairs agree on the three-bit example where roots see every two-bit projection and entries have even parity.

Inputs x and XORed row selection masks, in decimal. The logs include forced anchors, missed root counts, U and resulting parity masks.

|Pair|x|Rows|
|---|---:|---:|
|402|62515795938267|17920|
|604|966797181263817480900113|23611832414897981883398|
|615|5856368551026905501395|1128103225068544|

Private 69ecd2b1b324aaa681e0ab85b71843987b09b85fa6fd8285f4407db5ad69f750. CPython 3.13.12, bash "$E/replay.sh" for forced107 from Slot. Stages run separately, wrapper syntax checked. Seeds 10701,10702. First trial old witness, endpoints and random masks, 268 probes. Second trial complements all unread digits of the main representative, 110 probes. See logs for operation counts including graph visits and row operations. Worst pair per pass under 3.75M graph visits. No timing or compiler inference. Evidence 63baeb94bcaffff2775ceba3bc7fe7537a68e8e54919e238bfc9a898a9e1834a.

    021 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b d6036f206787580a4b0f6d8548b43e1579589ecf
    604 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
    513 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    615 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    402 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b

Next decide 513 by conditioning the simultaneous upper certificate on a few guard bits or constructing a residual conflict.
