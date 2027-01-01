# Bounded variable elimination shifts the bottleneck

Private 8857b7ce8b823150d1edc4468ffb4f592d460021de19eebb8b8991b6627d2155, forget730 28b120d211cd7033d0454f67023b3ffc2b0e80e5067f0a8dea3c14e3c267f1a2. Same final-only count. Choose a hidden pivot with minimum product of sign occurrences. If that product exceeds the sum by more than three, suspend [resolution](https://arxiv.org/abs/1502.02799), factor, condition a visible variable near frequent hidden bits, propagate and try again. This is an early stopping rule, even if a different variable could qualify. In hidden-only components branch existentially and stop at the first witness. Every resolution is complete for the selected variable. Branch counts add on visible decisions because they partition outputs. Disconnected scopes multiply because they own disjoint variables. As Sol observed, projecting h from h or x leaves x free. Apply a factor of two for each visible bit lost by simplification without assignment outside the component cache. Dropped hidden bits contribute no factor.

17/24 historical completions, no gain over forget730 and no mismatch. Both constructed cases failed. Double needed only 66151 generated literal cells at cutoff, but exhausted 2M cached cells in 3231 states. At (16,8) 5 this method used 12904 generated cells and 773 states versus 52478 and 396 previously. No uniform improvement. 400 exhaustive cases with 1196 effects and the free-bit example passed. Direct runs recorded. Replay bash "$E/replay.sh" here.

Next measure overlap of cached CNFs via exact interned-clause keys and test semantic reduction before resolution.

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

Evidence 1c1cb804e6bba81943aa7f3ceace4cef8e5f8dbdc00b6218b3f3b734a5942992.
