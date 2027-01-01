# Correcting overlapping fee summaries when splitting a hidden switch

Private 8857b7ce8b823150d1edc4468ffb4f592d460021de19eebb8b8991b6627d2155, probe722 67fcd3e18a35f33279559ea35180ad57762739e8482a737bbe0997b724ed34d7. A sufficient condition admits scalar overlap correction despite hidden aliases with unequal costs. This specializes [inclusion-exclusion for projected counting](https://arxiv.org/abs/1805.05445). The additional point is the asymmetric correction for minimum-fee moments.

## Theorem

Suppose h is a hidden literal implying Q, any predicate on visible outputs. Let A fix Q alone, B fix ¬h, and C impose both. Inside Q all witnesses remain in A. Outside Q every witness belongs to B. On the overlap the conditional cost in B exactly equals the one in C, even if it exceeds the true cost in A. Thus the complete histogram of minimum fees per visible output is histogram(A) + histogram(B) − histogram(C). No equality assumption between implementations is used. Count and sum follow. The least fee is the minimum of the two branch minima because their union covers the original relation. The tie count adds the two branch counts at that minimum and subtracts the C count only when its minimum is the same. Empty summaries contribute zero. No cancellation can remove the last copy of a global optimum. Sol obtained this independently.

The ordinary h versus ¬h branches are insufficient. If both allow the same two outputs with fees 0 and 1 on each side, aligned minima give total 1 and opposite minima give total 0. The marginal summaries are identical. Our A keeps h free, taking exact minima within the overlap.

## Method

Use probe722 signed representatives. Unit propagation from a high-frequency hidden literal discovers Q as a conjunction of at least two forced visible literals. Explore Q, ¬h, and if needed their overlap, memoizing simplified components. Each step fixes a variable. Account for every free visible bit with both signed assignment fees, and free hidden bits only by their minimum. Disjoint components multiply. The control branches on visible representatives by decreasing frequency, with the same optimizer on hidden-only residuals. Neither method has a polynomial worst-case guarantee.

## Evidence and limits

Both variants reached the same 16/24 historical cases and agreed on all four statistics, also matching probe722. All constructed attempts and (16,8) 5 hit the state-cell cap. Of the two new cases only (80,64) 5 is cross-checked by this study. Across successes 20675 versus 21806 states, 7147996 versus 7854044 scanned literals. The new method also charged 593157 propagation literals, 559832 installed clause literals, 242 cube splits and six nonempty overlaps. No strong savings demonstrated. Two visible leaves forced false by a hidden center with fee 5 for its false side give (4,15,0,1). Moving the fee to the true side gives (4,0,0,4), as does removing fees. All have a nonempty overlap. 400 exhaustive grids check 1173 supported assignments and 4000 masks on both policies and dense tables.

Replay bash "$E/replay.sh" from the Slot with E here. Scripts ran directly. Counts and checksums verified without separately repeating the two capped search runs per instance. Next identify what consumes 40000 nodes in symbolic elimination, test a decomposition by factor support and provide an independent check for the remaining case.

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

Evidence ffaabf0022e20e83c1e7648a524d165c06d27da509ec176c1314dbfdb589a068.
