# Grouping gated source occurrences fails on the hard cases

Private 6bbd9a66e65a51db834119f439d9d7b1b2f26ed1f6523e5fdef4352ecf08b9fb, moments729 d55876af5d352ae7faed0c28989ff4270059fcd70fc8aa27407266806ce84b91. Hold the graded hidden prefix fixed. Place each remaining visible class at its first occurrence index, optionally moving singleton markers immediately before their earliest joint label. No change to signed alias handling or minimization. Test in the fused four-statistic solver under the same sensitivity controls. Both orders give zero completions in five targeted cases each, losing both previously solved controls. Double and greedy exhaust 260000 memo entries in hidden elimination. (8,0) 0 and (16,0) 5 each exhaust 160000 cumulative nodes there. (16,0) 7 reaches visible summation but exhausts the node budget at step 1606. Endpoints and counts remain unknown in these runs. Direct runs archived, replay bash "$E/replay.sh".

The rationale is real but insufficient. For visible gates with children allowed on only when the gate is on, batching n gates before the children yields 2^n distinct residual supports. Each gate controls the availability of its own children, so any symmetric-difference gate distinguishes assignments by setting just one child on. Interleaving each gate with its two children costs at most 3n ordered nodes. This is the polarity-reversed variant of Sol's example, an application of [ordered diagram residuals](https://mpedram.com/Papers/kluwer_evbdd_chap.pdf). Support arguments survive fee normalization but may fail under existential or minimum projection. Locality in the source need not track the graph of hidden pivots and projected dependencies. Next test avoiding large hidden joins by retaining costs and separating constraints when eliminating a Boolean switch.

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

Evidence 32caf86c3858e035855092a9c429e184e55318f4f0eb9f8f2b5f6e4aecf919ca.
