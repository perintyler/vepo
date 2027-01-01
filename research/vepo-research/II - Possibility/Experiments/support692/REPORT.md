# Exactly 374 visible coordinates determine membership

Private 3e3e846784b1b4a8a987abbfae4c445c8e73196b9bef251f3abbc77da6ee610f. For the 16→0 unpriced ideal repair effect recognition problem of interpolate691 on promised B images, every fixed sufficient set of the 1923 activity coordinates has size at least 374. A CNF with 357 clauses and 623 literals on exactly 374 coordinates solves it. Adaptive query depth, minimum CNF length, membership without a promised image and other observation alphabets are separate questions.

## Lower certificate

An opposite pair consists of two B images, one accepted and one rejected. Any sufficient set must hit their visible symmetric difference. Conversely hitting all such pairs partitions the domain by answers as Sol explained. Equal coordinates can substitute for one another, so failure to produce a singleton witness proves little. This is [support selection](https://www.cs.toronto.edu/~meel/Papers/iccad22.pdf) for one Boolean decision on a restricted domain.

Support692 found 344 singleton differences. Fix a candidate violated visible clause on the negative side, impose the positive guard, and link the observations except the chosen reversed bit. Propagate, then branch on unsatisfied clauses using the anchor for undecided coordinates. Directly verify witnesses. Joining on the 344 leaves 46 failed-clause queries open. Adding their other labels gives 386 sufficient by packed unit refutations. Greedy deletion brings this to 374. The first 34 larger difference sets packed only 25 more disjoint witnesses. For each of the 30 extra coordinates, seek opposite pairs agreeing on the other 373 and on all previous differences. Restrict and shrink the difference on successful probes. No inference depends on the completeness of witness search.

Exact692 independently loads all 374 explicit pairs as physical differences from query 5. Both sides satisfy B and their newly computed guard decisions differ. There are 344 singleton, 23 double, two triple, three quadruple, one five-way and one twelve-way differences using 425 distinct coordinates without overlap. Thus the upper cardinality is necessary.

## Upper certificate

Recompile each of the prior 437 guard violations by a unit separator. Share only the chosen 374 observations, allowing all other observed labels as private variables on the violation side. Every contradiction succeeds. After pruning, the 357 clauses have widths one to four. Packed checks establish each under Q and refute each previous guard failure under B plus these clauses. This preserves exactness even if the discovery heuristic misses other separators.

The singleton search used 572 queries and 14292250 scan charges. Deletion used 16789255 packed literal-lane charges. The subsequent disjoint search used 126 queries, 2144295 scans and 12389188 packed charges. The final restricted interpolation needed 3831882 watched literal visits and 747183 packed charges including its simplification. Direct verification of pairs charges 8626684. These separate phases exclude earlier guard discovery. The supplied upper test has no query-time SAT calls.

Replay bash "$E/replay.sh" from the Slot with E here. Prior interpolate691 df4214f22c0d1532a55196cedfc3d3798b6a85676f1892f4f8edcd595cdfb003. Next integrate paired optimization and the visible guard on native data.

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

Evidence ae3eb5030d179ebd282652da284cfcd451a9c739079490b1d5f773bbe0b8f9bc.
