# Independent source counting by existential removal

Private 8857b7ce8b823150d1edc4468ffb4f592d460021de19eebb8b8991b6627d2155, moments729 d55876af5d352ae7faed0c28989ff4270059fcd70fc8aa27407266806ce84b91. A different formulation and a different algorithm. For the total alone fix the old representative at its given valid assignment. Caller activities are functions of visible labels, all comparisons fix one label vector, and no physical change is forbidden or capped. Therefore existence of at least one old endpoint is enough. For each final image the original old assignment extends it to an admissible pair, and any feasible pair gives such an image. XOR against the fixed old labels is a bijection. This argument does not compute distances or enumerate physical aliases.

## Method

Encode the hard final theory directly on new physical variables. Assert the chosen caller activities and add an exact Boolean equivalence for each occurrence, with a distinct flag namespace. As Sol observed f implying x overcounts flags if x must hold. Remove fixed variables after unit propagation. Existentially forget every remaining physical bit by [resolution](https://arxiv.org/abs/1502.02799). For clauses v or A and ¬v or B keep A or B unless tautological, for all pairs. These conditions are necessary. They exclude exactly the simultaneous need for both values of v, so a satisfying assignment of the result always extends. Forward or backward subsumption can remove a superset clause. The surviving formula involves only visible flags.

Count with disjoint branching on flags, multiplying separated residual components and counting free bits discarded after simplification. No paired formula, price optimization, moment diagrams or signed SCC contraction used here. Shares pinned inputs, unit simplification and component routines. Wide resolvent sets are exponential. Even k positive and k negative binary clauses with distinct other literals can generate k² clauses removing one variable.

## Controls

Initial transient memory pressure led to a 240000-literal pilot on double and a 144MiB guard. Plain elimination filled the guard on generated literals. After headroom recovered use a 600000-cell bound per phase with a 240MiB periodic RSS stop and 40M per work counter. Apply forward subsumption to candidates of length at least three and try backward subsumption on lengths up to five. Preserve direct attempts and refusals.

17/24 historical totals independently match moments729, including previously less well verified (16,8) 5. That instance generated 52478 charged clause cells, retained 2408 clauses, and needed 396 counting states. Both constructed examples fail the subsumption guard. The same holds for historical (16,0) 7 and five cases at (8,0). (16,0) 5 exhausted generated cells. No new coverage. Both plain and subsumption variants agree with exhaustive counts in 400 tiny cases with 1196 distinct outputs in total. Seed 718 without mask draws, thus cases differ from moments729. Replay bash "$E/replay.sh" with E here. Direct runs recorded once.

Next alternate bounded elimination and disjoint branching before large sets of resolvents arise.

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

Evidence a5bdffcd967b39e34fc788a4ea67cd7fa9d8cfa6a6b4479c5301f7db46e6dcdb.
