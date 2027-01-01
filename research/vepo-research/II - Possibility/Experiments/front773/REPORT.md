# Dual pruning helps but still exhausts the Pareto budget

Private bb959f2628803b4ea3576d14e16ea6e559599aa4ac9513f6b3da28fc5e85dbd4. bracket772 534a17295157238bde8cfae84472318f35bfe2d5595fda984f9cde0194135116. Same double mode at 426 with 65,536 labelled bytes. Replay bash "$E/replay.sh" from Slot. Direct runs preserved.

Use the exact supporting scalar aH+bB from bracket772. Every improving or tying feasible assignment has score at most U=aH₀+bL. Compute each node and relative degree's minimum scalar. For each occurrence propagate the parent's admissible ceiling minus its local charge and the other child's minimum, eliminating impossible degree splits. Merge incoming offers by maximum, including equality as Sol emphasized. By induction this keeps exactly the states with some scalar-admissible completion. Decomposability ensures a best compatible sibling exists. Then emit all nondominated (B,H) pairs inside each ceiling by ascending B and strict decreases of H. Equal objective pairs sum multiplicities and retain one witness. Strict dominance at equal node and degree permits substitution in any completing context for the lexicographic objective. Worst-case frontier size is exponential. This combines [biobjective search](https://coral.ise.lehigh.edu/~ted/files/papers/BICRIT2.pdf) with exact inside and outside scalar bounds.

Pruned and unpruned both stopped before retained point 250,001. Peak widths seen 504 and 136, respective candidate products charged 1,340,818 and 405,522. Different progress before stopping precludes a total comparison. The scalar pass narrows 592,576 degree states to 36,157 including the root. All 848 small distance classes matched brute force optimum and multiplicity for both methods. No new answer under the target cap. Inspection of the known supported witnesses found just two labels differ. IDs 395 and 400 are two chunks in crates/vepo-cli/src/team.rs priced 56 and 5,319. This suggests a possible explanation of the gap. Whether they always exchange remains open. Next partition on ID 400 and separately bound each side against the original population.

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

Evidence 3374bee0492da3e0a43ee0543adac985d23aa43e0b1525c60858a7dc26c50a09.
