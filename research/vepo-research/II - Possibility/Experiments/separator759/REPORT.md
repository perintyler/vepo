# Balanced visible separators and independent hidden counters

Private c634b32fd499103a695fd3b978c57270a8ab356250b2ed8beff3fb3a635cae97. dynamic758 eff4c5d7d956913ece5cfd133a355e6fafc7ba32acc57807cdd4b0da6caf1770. Direct runs retained, replay bash "$E/replay.sh". 

Fix hidden Peel, visible Replan. Use an unrestricted minimum-degree fill solely to choose the visible diagram suffix. Each eliminated vertex and its later neighbors form a bag, attached to the earliest later neighbor whose bag contains the remaining clique. This gives running intersection by induction. Recursively pick weighted centroids with weight one per remaining visible vertex at its own bag. Emit unassigned visible tests in centroid bags first. Each surviving child has at most half the previous weight and each emitted test occurs once. Also compare reversed suffix. Graded bucket phases are unchanged. This is an ordering heuristic for [knowledge compilation](https://arxiv.org/abs/1106.1819) and [edge-valued diagrams](https://mpedram.com/Papers/kluwer_evbdd_chap.pdf). 

All nine hard runs failed at 160k. On 16→0 case 5 the centroid variant reaches visible step 703, maximum projected arity 166, after 10,993 bag entries and 33,193 centroid visits, width 40 depth 8. All other hard runs failed in hidden projection. Both controls match peel745 for all three orders. Double cumulative nodes 40,685 graded, 51,185 centroid, 48,451 reversed. 400 exhaustive grids and 4,000 masks matched on centroid. No timing or execution claims. Next measure how much of that cost actually survives the phase boundary, then bypass linearization by counting normalized residual functions at separators.

## A lower bound for this class of linearizations

Sol supplied this construction (REVIEW). One center bag contains hidden h and free visible t. First child reads m visible x bits with hidden z_j = h AND x_j, one width-two bag per triple sharing h. Middle child recursively represents W earlier visible bits. Last child reveals visible y=h together with m−1 free bits. Set innermost m=1 and otherwise m=W. The center is a strict weighted centroid of the 1+2m+W visible bits. Use balanced trees of the triple bags and right bags containing h for logarithmic depth. Root the middle child at its center. Width remains two. This argument permits a decomposition joining disjoint components and the specified child order. It makes no claim that our fill heuristic must choose it.

Charge each hidden one a unit, all visible assignments feasible. Immediately before the deepest last child all x tests have passed and all y remain. With c_i selected left bits at level i, the residual fee is the sum of y_i(1+c_i). Its differences at zero and each unit y vector recover every c_i even after arbitrary additive shift. Hence a single ordered additive diagram needs at least the product of (m_i+1) residual states including terminals. With k levels, m growing geometrically, total n exponential in k, this is 2^Θ(log² n). cut.log verifies 2, 10 and 140 residuals for 2, 32 and 262,144 prefixes. Powers of two for the z fees give exponential width already at a single level. Grouping each selector with its own bits or keeping a product of factors avoids this cut. Thus bounded width and depth alone do not imply polynomial compilation for every such order, even at unit costs.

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

Evidence c6686eee204fc0b5f8a31e08521e933b4a9d8ca439aca30553e433a3c353846e.
