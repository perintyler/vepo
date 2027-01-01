# Clipping hidden fees against a known cutoff can enlarge the diagram

Revision 6bbd9a66e65a51db834119f439d9d7b1b2f26ed1f6523e5fdef4352ecf08b9fb, slack739 4352a5a617dec6d452c3f7334c1cdd2fdaade8f0df443a9d7887dc2fbcc5dec7. No new success at one extra flip. **18 of 26** complete versus 19 without clipping, and all 18 agree exactly. Double now exceeds 160000 cumulative nodes early in visible summation (previous 96973 total at k=1). Greedy fails during hidden elimination instead of visible. Even with distance two, (8,0) 0 only moves from hidden bucket 488 to 491. No runtime inference. These are comparisons of cumulative creation under a ceiling, only double has an exact matched k=1 prior success. Most earlier controls used k=2.

Use [bucket elimination](https://ics.uci.edu/~dechter/publications/bucket-elimination.pdf) with a threshold from native738. Sum the independent minima of all active factors including constants and unary fees. In a hidden bucket remove the current factors and unary from this lower bound. Subtract what remains from the threshold. Any bucket fee strictly exceeding this allowance cannot occur in any surviving completion by additivity, even if the factors depend on overlapping variables. Erase the corresponding branch inside fused operations. Replace the consumed charges by the resulting factor minimum. Normalize allowances by subtracting the extracted shift and include in the operation key as Sol emphasized. Above the maximum possible fee the allowance is immaterial. Cap it at a sum of diagram-path maxima. Only the requested coefficients through threshold are reliable.

Small tests include 400 grids, 1173 fixed effects and 4000 signed filters, with feasible filters also tested at the minimum and one below. The sum of independent minima on double only rises from six to eight during hidden elimination against the true 53. Threshold-dependent residuals can split a previously shared computation even when few branches are removed (332 cuts). This rejects the proposed policy under these caps. Charges for the initial nearest solve are separate in successful traces. Direct runs archived, replay bash "$E/replay.sh". Next vary source-local ordering in fused elimination, keeping the old allocation control.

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

Evidence fb519ce5cff475faf2fa5e3add162b8b5838da9f352d4c550647c2ae6f143344.
