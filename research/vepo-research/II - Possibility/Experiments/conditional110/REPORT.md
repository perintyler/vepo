# Optimal two-entry service on 604 by deliberately choosing the first miss

For the minimum dictionary objective of navigate105, all four simpler pairs now have **exact optimum two** for the worst number of addresses used per source over all lookup roots. The new case is 604. Its previous fixed dictionary provably requires three (forced107). One entry would require 2^80 dictionary rows because every file choice is observed somewhere. The new construction needs exactly the main trace count, 78446527034305353351168. This is the same spelling observer, with no build or runtime implication.

## Key step

As in twins109, keep one representative per main trace. All listed donors and switch 57 are always read by main and invisible to every root with possible exceptions. Upon setting switch 57, main only gains observations. After that, its read predicates are independent of the remaining donors. The earlier sufficient test needed six donors but found only five. Exact secondary visibility conditions can all coincide with the five potentially paired demands. That first attempt consumed 338721 Apply cache entries and did not close the proof.

Consider a root and an output b it reads that main fails to read even after switching. If that root had at least one other exception before switching, call b paired here. The predicates for pairing at 3 and 11 each imply that the switch was zero and the desired digit was one. This implication allows them to share a donor with all the singleton outputs. The higher-order issue is guidance for the **first** entry. If the switch is zero, fill all shared outputs with zero. Now every missed root requiring a shared answer after switching needs a one. Indeed a remaining paired answer must be one by implication. An unpaired one is the only original exception on that root, and it disagreed with zero. If the switch was already one, no paired answer in the shared class is possible. Every missed singleton needs the opposite shared bit.

Thus at switch one fill 2,3,11,12,21,35,40,44,53,72 from bit 63. In either state fill 58,73,75 from 1,8,10 respectively. Other missing digits default zero. Use the ordinary main entry and then the main entry after setting the switch, setting each individual donor to its target, and setting 63 to one if previously unswitched or flipping it otherwise. This covers all roots together. The adaptation to [covering arrays](https://arxiv.org/abs/1901.05386) is a second entry constrained by who misses the first, with the projection varying by trace.

Sol conditional110 suggested a complementary pair of final values and identified impossibility if both mixed and matching pairs are needed. Its preliminary suggestion to use the forced value initially misses a cross-root conflict. A tiny example reads coordinates s,d and z when s is one from main. A second root reads i and additionally z when i is one, a third reads j. Fill unseen z with zero. At s one fill i,j from d. Filling both with one at s zero fails on x=20,22 in low-bit-first s,d,i,j,z order. One root needs i=1 and z=1 while another needs j=0. Initial zeros work on all 32 sources.

## Evidence

Private 69ecd2b1b324aaa681e0ab85b71843987b09b85fa6fd8285f4407db5ad69f750. Same frozen whole87/moment88 source model. CPython 3.13.12, bash "$E/replay.sh" from Slot for conditional110, stages exercised separately and wrapper syntax checked. Pair 604 used 1755786 edge visits, 1819 diagram nodes and 2606 Apply cache entries including direct closure on 33 inputs with 1039 rescued roots. Endpoints, old worst source, simultaneous paired condition and random seed 11001. Other three pair regressions exploratory as in DEVIATION.md. Evidence 0d4cbb68c842f40196462af4e943fe699727416a1ffac8c502e74fff9ebbe071.

    021 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b d6036f206787580a4b0f6d8548b43e1579589ecf
    604 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
    513 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    615 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    402 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b

Next automatically choose switches and donors, verify the two entries against source and assess the fifth pair.
