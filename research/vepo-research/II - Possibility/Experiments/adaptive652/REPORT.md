# Sharp adaptive read complexity of optimal source repair

Private 2dfc8658b16c7eb98994bafdddcc371ac2f2505780fa79af347a067b42f1387a. Same promises as observe651. For each interval and layer the worst-case minimum number of deterministic probes to raw Boolean coordinates equals the minimum fixed support size. Reported pairs are original and grounded. Masks means every nondominated edit with all numerical prices omitted. Neither query requires validation of the input promise.

| Interval | Masks with prices | Masks |
|---|---:|---:|
| 32→24 | 3,3 | 3,3 |
| 24→16 | 2,2 | 2,2 |
| 16→8 | 19,17 | 10,9 |
| 8→0 | 7,7 | 7,7 |
| 16→0 | 18,17 | 9,9 |

## Certificates

For prices the upper bound is observe651. For masks only, use guard bits and residual feasibility tests. upper652 checks disjoint possible paths across components. selector652 checks that at most one component admits multiple choices. In that component bound toggles exactly, bytes between constant terms and sum of all possible terms, and paths between mandatory identities and all possible identities. A path is mandatory if absence of all its terms contradicts the old theory together with guard pattern and edit feasibility by unit propagation. In both directions of each candidate pair a lower bound in some coordinate strictly exceeds the other's upper bound. Thus simultaneous feasible candidates remain incomparable, and all other components add the same triple to both. Omit all price-only inputs. This proof depends on those checks.

For the lower bound use [block sensitivity](https://theory.cs.princeton.edu/complexity/dectreechap.pdf) on promised models with structured outputs. Conjoin F with F toggled separately on each of the disjoint blocks from observe651. For each trial also fix the old guard pattern and enforce absence of residual obstructions. Obtain one model and evaluate the exact answers at that model and every single block neighbor, validating old feasibility and proposed repairs. A correct tree at the anchor must read some member of each block changing the requested output, or the entire transcript on the neighbor could be the same. Distinct blocks force distinct reads along this one path. Use the last successful anchor in main.log except grounded 16→0. There the original 25-switch block gave only a partial result. joint.log replaces it by a 39-switch difference by solving with a second copy constrained to agree on all other blocks, then checking the resulting neighbors. All anchors serialized as hex with bit i for variable i.

Sol's control shows the equality can fail. F says z implies w equals b if a else c, the new guard requires z, and singleton callers pin a,b,c. No chunks. Every input has a unique optimal mask, empty if z holds, otherwise z and possibly w. Each of five coordinates has a singleton witness. Query z, then if necessary a,w and the selected bit. Exhaustive decision recurrence on the 24 old inputs gives depth four and fixed minimum five.

## Reproduction

Run bash "$E/replay.sh" in the pinned Slot with E here. Uses observe651 controls 2c5ba2d481d511060380c44376386b04af7cf4b49be0d01a21adb426fb7b9e70. Next integrate the sparse repair diagram with native source audit and executable probe certificates. Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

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

Evidence c36665455733f0f8b29a4e805f9b4f50fae996a03bc4b2ef92916f533a944146.
