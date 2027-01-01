# Selection and audit status

From 499bf79387aba8008735b48000a094aec6cd57e5b2d42846dc8e624b32532298 to bb959f2628803b4ea3576d14e16ea6e559599aa4ac9513f6b3da28fc5e85dbd4, op 3806, guarded four paths on vfr-1219-possibility. Corrects native767 ac8a557a395ac39f34fb3eadb55ccacd6f44f34459158548660c102cc06ce07f and the extra-distance response of native755. For a selected output the materialization audit confirms the matching source mask. The pinned optimization gives minimum distance for that output. Only the nearest query also warrants global optimality. A selected arbitrary or extra-distance result now has nested audit status verified and unchanged outer status selected. Preserve the earlier nearest response and lift API.

Sol suggested three distances in one small fixture. With two mandatory and two independent changes we exercised actual optimization and mocked the source interface, checking layer 2 optimal, 3 verified and 4 verified. Full real double native invocations at 426 and 54 are field-for-field equal to the two prior archived responses except the corrected status. Direct Python tests 410 passed. Configured check ran Rust formatting alone with host Cargo.lock warning. No Rust tests or execution of mixed source. Direct evidence and scripts saved, bash "$E/replay.sh" from Slot. No algorithmic change to [projected counting](https://arxiv.org/abs/2305.19212). Next compute all conditional label counts from the labelled circuit.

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

Evidence 0fb2837647864b04d80991621899be1090c9aefcd534d191f996d24470c2fc47.
