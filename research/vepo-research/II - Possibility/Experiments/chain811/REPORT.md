# OR chains preserve counts but do not bound elimination width

Private a496f9b52fa63acc5c1abb4997939b22a556b36812d6ad7092e675a18afb46c1. split810 c419a43bad7102fdaec2c86e8c9dcfef9964e2d19e08e18c2be7c3a5d981ced1. Verified bash "$E/replay.sh" from Slot. Matched cases and objective definitions from hidden809. Before running the two arms diag showed an all-visible clause of arity 25 and a 17-literal clause with 16 hidden variables. Dated amendment added a second arm decomposing mixed clauses too.

Introduce a bit for each successive OR of the first two through the first n−1 literals, and require the last OR with the remaining literal. Encode each intermediate by a two-way equivalence. Given the original variables every bit is determined, and its price is zero. All-visible clauses allow the prefix bits to enter the counting phase with exactly one satisfying extension. Mixed prefixes depend on hidden assignments and are eliminated with them. Sol's counterexample to forward implications alone is 001, allowing either first prefix value. Standard definitional extension, tested on 300 small signed clauses and one 150-way OR, whose exact count is 2^150−1 using maximum arity three.

The eight completed comparisons reproduce every coefficient in split810. The second arm brings hidden maximum arity for both signed cases down to four from 12. For 16→0 case 7 the first arm reaches arity 17, and even the second encounters an induced scope of 18. Thus small constraints do not guarantee low [elimination width](https://ics.uci.edu/~dechter/publications/bucket-elimination.pdf). Keep the guards. Next accumulate linear balances on a decision diagram of the exact physical projection using the original unchained constraints.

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

Evidence a751582ec8983e90c6e0112cec77f2a0a00e5c43fb02d6ee1891f3c63bb9f6a1.
