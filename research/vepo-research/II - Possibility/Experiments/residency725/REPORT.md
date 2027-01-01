# Sensitivity to cumulative diagram allocation

Private 8857b7ce8b823150d1edc4468ffb4f592d460021de19eebb8b8991b6627d2155, cluster724 1586f66967df9f57f0bf0e2df7a01e17df1a0565b39b043ff992c08b4dd32b3b. A new control changes cumulative guards from 40000 nodes and 80000 memo keys to 160000 and 260000 with a separate 360MiB peak RSS stop checked periodically on macOS. No algorithmic speedup. Same graded order and [project-join](https://arxiv.org/abs/2008.08748) computation as probe722. Reached 18/24 historical instances instead of 17, still neither construction. Prior 17 aggregates agree.

Largest new aggregate (16,0) 7 has about 2.1853031964 × 10^227 visible results with 3072 minimizing the physical fee at 55. Two partitions by IDs 1087 and 258 independently reassemble the four statistics, with all four branch minima verified by pinned EffectFamily. Same aggregate logic shared. 71310 created nodes, 70717 memo keys, 142522 apply calls. At bucket boundaries at most 4906 nodes were needed by the joint active factors, including terminals. This excludes temporaries, memory of completed caches and any non-diagram storage. The Python study retains its unique table. No inference of peak bytes from reachable counts.

The first tuple in scope.log is maximum boundary size with bucket number (−1 initial) and table length including two terminals. The second and third are the single-factor peak and maximum creation delta as in cluster724. Following Sol's invariant, count each reference from an active root, plus each incoming edge from a reachable parent. Propagate to both child edges only on a zero crossing. By acyclicity these positive counts mark exactly the reachable union. Compare to a fresh traversal at setup, every 97 steps and at completion. As before direct evidence scripts were run. Replay bash "$E/replay.sh".

Double now completes hidden elimination and exhausts allocations at visible step index 1786 in the whole order, with completed-factor union maximum 21542. Greedy stops at the last hidden variable after a union peak of 31433. Other failures stop earlier. (8,0) 8 reaches 40081 live nodes even between buckets. The next test fuses hidden multiplication and minimization and directly sums visible residuals without intermediate moment diagrams.

Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

```
pair 96 80 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 51 63
pair 80 64 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 63 80
pair 64 48 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 d6a66552d3a40af452bba197cec284890bd8ccb9 80 80
pair 48 32 d6a66552d3a40af452bba197cec284890bd8ccb9 1837df17cdfa2d216028bc45863d659facb10549 80 87
pair 32 24 1837df17cdfa2d216028bc45863d659facb10549 551a7f51a598cfb1e99f026dfd95590e8cd4e543 87 88
pair 24 16 551a7f51a598cfb1e99f026dfd95590e8cd4e543 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 88 94
pair 16 8 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 94 169
pair 8 0 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 d6036f206787580a4b0f6d8548b43e1579589ecf 169 195

```

Evidence 5dcf496fcf96ededcac8b94cccc2fc3fe32609cdbdbc198462f2f4a6ba86bc8b.
