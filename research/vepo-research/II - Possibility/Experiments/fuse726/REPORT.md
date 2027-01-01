# Fusing hidden projection works better than the visible evaluation it feeds

Private 8857b7ce8b823150d1edc4468ffb4f592d460021de19eebb8b8991b6627d2155, residency725 1c5ddce7492e84dee4416a4a6d0931419cbae9890261687a990f65b72e9bb773. Both constructed examples now finish the hidden phase at 53135 and 80246 cumulative nodes, with 17122 and 24821 reachable nonterminals respectively. Both exceed 40000 cumulative and fit the separate 160000 sensitivity control. Greedy could not complete hidden elimination with the original binary Apply even at 160000. No exact final answers on either yet.

## Algorithm

Within a graded elimination bucket split the factors at the hidden variable. Compute one function by minimizing the costs of the two collections. A collection's pointwise fee is its branch offset plus the sum of remaining factor fees, infeasibility absorbing. Remove constants, collect offsets, subtract their common minimum and sort whole alternatives. Drop the more expensive alternative with identical residual multiset. If the cheapest is constant, return it since residual costs are nonnegative. Otherwise recurse on the earliest decision occurring in any factor, memoizing the normalized key and restoring the entering shift. Pointwise Shannon expansion commutes with the sum and minimum through evaluation at a fixed remaining assignment. This fuses operations on [edge-valued decision diagrams](https://mpedram.com/Papers/kluwer_evbdd_chap.pdf) under [graded elimination](https://escholarship.org/content/qt6484j1kw/qt6484j1kw.pdf?v=lg#page=165).

As Sol observed, offsets must stay with the corresponding multiset. With f=2x and g=2(1−x), min(f,3+g) and min(3+f,g) differ. Collapsing repeated f in min(f+f,3) changes the value at x=1.

## Limitation

The visible solver charges unary fees, factors disjoint scopes and caches conditioned multisets, accounting for free variables absent after a split. It retained too many dormant factors in its keys. At double 26748 visible states already exhausted the two million joint cell budget. (16,0) 7 needed only 23130 nodes through hidden elimination but still exhausted the tuple guard. Just 15/24 historical samples finished. They match residency725. Tiny checks verify 1173 pinned effects plus 4000 requests against exhaustive and dense. Replay bash "$E/replay.sh" with E here. Scripts run directly. Next sweep only active factors or eliminate them by bucket, retaining the same hidden pass and budgets.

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

Evidence 30cbbb767d948b23e75ac476ea283f9315fa6c60a8515796e9360d8b6ac14d56.
