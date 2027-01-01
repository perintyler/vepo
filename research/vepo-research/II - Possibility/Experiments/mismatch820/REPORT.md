# Exact free-edit dimensions after mismatch pruning

Private a496f9b52fa63acc5c1abb4997939b22a556b36812d6ad7092e675a18afb46c1. mates819 c0a9f43f781a00399ff51d3bcdb337750be4af78f24595345b274b19988179f4. Verified bash "$E/replay.sh" from Slot. Same optimal family, maximizing minimum physical distance minus number of occurrence changes. Every case checked.

Compute disjoint must-zero and must-one masks per labelled proof. Literals extend a child, products union within disjoint domains, disjoint alternatives intersect. At each sum expansion of a proof pair, compare positive requirements of either child against negative requirements of the other. If two distinct representatives must differ or any such representative carries multiple occurrence aliases, every extension disagrees on more than one occurrence. Its contributions to equality and every original-coordinate Hamming-one count vanish. Complementing a common representative does not change disagreement, as Sol pointed out. Pruning only sum edges suffices for soundness. This adds a forced-literal test to the [aligned product](https://cdn.aaai.org/AAAI/2008/AAAI08-082.pdf) and reverse traversal in mates819.

All 25 prior complete outputs matched every free and partial count. Their paired states fall from 387348 to 173424, with a decrease on every input. Greedy now completes in 102678 instead of hitting 500000. Across all 26 cases there are 276102 paired states, 439062 dependencies and 350318 outside updates. The tiny exhaustive controls pass. All exact free sets coincide with free818's weighted upper candidates, a finite fact only. Double gives **337 free, 401 partially paired**, greedy **287 free, 418 partially paired**. Across cases 3876 are free and 3273 partial. These labels refer to occurrences, and arbitrary subsets of a single case's free labels can be toggled on the exposed family. The exact number of independently togglable single labels cannot exceed the reported dimension by definition. Larger independent groups and changes to executable semantics remain different questions.

Next use these certified cylinders to compute the exposed family once with free coordinates absent and add them back in a single binomial convolution.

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

Evidence 8972186c24410623e89bccb522d0b40fae2f4f31e0944a1a204cba857e507a0c.
