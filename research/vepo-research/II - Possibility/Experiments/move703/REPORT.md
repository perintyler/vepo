# Variable corrections across seven intervals and a real reversal of dominance

Private 947a63d5516d31927df996e07031ff4fdfc8ec8f5a0798a8a888636d82a00960. Same 24 inputs as learn702, exactlift666/sample.log 62af43c7c146ede87e2f6f5e0f0f25769cae224819910fd3f4ae7adae24bffdd. Per-interval maxima in independent corrections were 1,4,2,0,1,15,9,15 in sample order. Five intervals exceeded one. 19 samples certified at least one, four had no eligible candidate and one failed the lower test. Source model only.

## Proof

Find switches that can simultaneously vary in the old witnesses, each modifying exactly one private occurrence and leaving callers unchanged. Keep the final witnesses fixed. Propagation from F and caller equality forces the final activation of each of these occurrences back to its initial value. The private occurrences are on paths outside all anchor changes. Their physical scopes are disjoint from each other and from every anchor mismatch. Consequently any repair must spend the size of each toggled occurrence in bytes, the union of their paths, and at least one physical mismatch per toggle.

Solve a single relaxation omitting those private observations, waiving path charges on their files and physical charges on their scopes. Compare every efficient priced XOR with the anchor. When equal, every relaxed optimum lifts using the original endpoint witnesses with only the selected old toggles. As Sol emphasized, all three added lower bounds are attained together for every such witness. Strict dominance transfers under this common translation. A tied efficient image cannot make an additional hidden occurrence change because all those bytes are positive. Each subset is readable from any efficient XOR. This is a sufficient certificate constructed by signed propagation and [multiobjective dynamic programming](https://arxiv.org/abs/1802.08637). Lower703 adapts image_front.py 36615d9af769343ea29418e7c1b91a966c5d2865633d964c4c1fe918f781b496 with explicit zero charges.

## Work and adversaries

5816 individually possible single occurrences reduced to 327 forced and 159 eligible. Greedy packing and lower testing retained 145 summed dimensions, with no independence assumed between samples. Anchor solves 569 states and 810190 scan visits. Discovery with 21 lower solves took 561 states and 1561304 scans plus 169219 row and 475237 upper charges. Four further direct probes on each positive sample agreed, using 2212 states and 3532475 scans. Probe subsets repeat on small cubes. 160 tiny anchors checked exhaustively, 40 accepted products and 90 selected inputs checked. A shared path collapses two charges to one. With two terms gated together, changing one hidden gate also defeats the two-mismatch bound.

On 8→0 sample 5, switches 407 and 105 perturb two files by 71 and 1097 labelled bytes. The sole anchor price (13,7824,29) would predict (15,8992,31). The direct solver also returns (14,9242,32). Audit703 isolates the cause. Waiving paths alone admits an additional price (12,8074,30). Waiving only physical mismatches did not. Paying for a file can reveal a different efficient repair using that same file. Next compute all such reversals through one objective carrying optional file identities. Replay bash "$E/replay.sh" from the Slot with E here.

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

Evidence dde1d2e21f406bb9887e0f26a5307ee4f1ecd02e020b5eda9ef19dcee819c00e.
