# Two distinct mechanisms for lost dependencies

Private a496f9b52fa63acc5c1abb4997939b22a556b36812d6ad7092e675a18afb46c1. hidden809 c3aeb302b3b92ff7f743f4da07a6d076a2702d66d8e561282849bf565ebf9097. Verified bash "$E/replay.sh" in Slot. Same source pins and objective definitions as transfer806. Reuses the exact physical factors and binary restrictions from hidden809. No new source discovery.

Let S be all minimum-price visible vectors at minimum physical degree d, and R the Boolean vectors obeying all their affine and pairwise constraints. Sol confirmed the key criterion. The price is linear and therefore constant on the affine hull. All feasible vectors in R whose minimum degree equals d are in S. Conversely every winner belongs. Thus the induced808 total minus the sum of feasible masses counts impossible outputs. Summing other degrees counts outputs at the wrong minimum. The two quantities are disjoint.

Translate the equations through signed aliases, fold constants, materialize equations of arity at most six as hard constraints, and keep other affine charges in integer histograms alongside the minimum physical cost. Use [bucket elimination](https://ics.uci.edu/~dechter/publications/bucket-elimination.pdf) over visible variables, multiplying on disjoint eliminated coordinates and adding counts when deleting the current bit. No hidden multiplicity survives the prior minimum step. Check the final target by exact integer equality. Verified 300 tiny random factor systems including hard conditions and complements.

|case|winners|impossible excess|lower degree excess|higher degree excess|visible arity|insertions|
|---|---:|---:|---:|---:|---:|---:|
|double path|29032972288|0|0|0|10|3899|
|double sign|332365824|0|0|0|3|382|
|greedy path|83271364656733312718954063855616|11822194154631653778361339183104|0|0|12|71311|
|greedy sign|184411717632|0|1187164392407040|123753873408|3|1051|

On these misses the two mechanisms separate completely. Both models have local nonlinear fee terms, yet the file-level case loses only feasibility. The signed case loses only degree. Counts omit the work of finding the optimum and discovering the fixed bits and binary supports. A low number of final insertions does not enable skipping that work without further proof. Next eliminate the remaining arity guard through symbolic wide clauses and test the same partition.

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

Evidence e180ff80fc186810e3fa00c9dc307d495c312565f6da449f66db2d5eb0a7a3f0.
