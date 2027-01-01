# One interleaved order completes all 26 full projections

Private c634b32fd499103a695fd3b978c57270a8ab356250b2ed8beff3fb3a635cae97. boundary760 beb5043c4a1df8465b505f3cd84e97f316e604d717d27bb536cd10d5ae7c5f54. Inputs and projected cost predicate unchanged. Direct runs archived. Bash "$E/replay.sh" from Slot.

## Decision and result

Use the boundary760 histogram of normalized residual functions. At each step choose minimum current filled degree plus two for a visible variable, hidden first on ties then integer ID. Each later-neighbor clique includes every surviving dependence by [bucket elimination](https://ics.uci.edu/~dechter/publications/bucket-elimination.pdf). The histogram invariant permits this interleaving without summing over hidden witnesses. Compared with [tree decomposition based projection](https://arxiv.org/abs/2305.19212) we track minimum cost responses and use bounded delay as an ordering heuristic. No optimality guarantee.

All 24 historical inputs and both constructed inputs complete, including six beyond the earlier graded methods. Four totals new beyond boundary760. 8→0 cases 1 through 3 give the same 109-digit count as case 0, mean 178.850947356. 16→0 case 5 gives **2.564993336632605 × 10^240** outputs, uniform mean minimum distance **359.426791828**, minimum 13 with 3,840 distinct visible winners. Exact count and sum in scope.log. Both signed branches of label 1052 together reproduce all four statistics. Similarly for 423 in the three smaller recoveries. Earlier totals match exactly and Nearest agrees throughout on minimum and multiplicity. 400 exhaustive grids, 1,173 effects, 4,000 masks. The new totals warrant independent verification.

On the largest recovery 8,517 graph edges with widths 40 hidden and 20 visible, 65,723 cumulative nodes, 207,355 memo insertions, 61,112 signature products and 7,264 peak keys. At delay eight the same widths yielded 33,885 nodes and 1,166 peak keys with 9,804 edges. Delay zero hit 160k. 80→64 case 5 falls from exhausting 160k to 5,007 nodes and eight peak keys. Double and greedy require 11,814 and 19,367 nodes compared with peel745's 70,585 and 116,226. Different operations per node and added histogram costs. These results demonstrate cap coverage, without runtime or build claims. Secondary orders agree in all nine comparisons. Zero uses boundary760's original ID ties.

## Limits

Sol's binary weighted star with n visible leaves and one hidden center h has cost 2^i for disagreement on edge i. For any fixed delay all but O(1) leaves go first. At the join before h the difference between its two possible costs encodes all assigned leaves since powers of two have distinct subset sums. Exponentially many normalized keys arise at width one with binary weights. Unit charges here avoid this particular pathology. Sol's second example attaches visible pendant bits and triangles to centers on a path. Each center gets t triangles with 2t greater than one plus the delay. Pendants go first and their unit disagreements produce exponentially many joint residuals distinguishable by single center flips. Our algorithm keeps these messages on separate centers. Thus this second argument bounds the global histogram only.

Next verify totals using a separate final-only Boolean formulation with integer diagrams, then extend the residual responses to a full distribution of repair costs.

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

Evidence 980f4b8be01d30f3557aadb1e6869039ec5a02c2f79516b83f1f4110c7d0a288.
