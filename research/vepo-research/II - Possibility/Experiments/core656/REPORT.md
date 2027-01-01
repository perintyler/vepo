# Stable repair programs on distinct rule families

Private fe7f5cd1e657727a56b4f72a3a2c5e825e665ab13fdd390efda9dd07f428f4b5. Keep guards, caller conjunctions, occurrence prices and variables fixed. Vary the old hard rows applied to both endpoints. The sparse programs of frontier653 give the complete same answer on every retained old input across an exponential family of theories. Variations here include relaxation of structural clauses. This first count concerns Boolean domains. It does not imply different visible sources or even enforce valid attachment in the weakened formulas.

## Stability lemma

Suppose a program gives every nondominated repair for every x satisfying a base B. Strengthen B by any constraints on variables untouched by every proposed edit. Every retained x and each of its former optimal repairs agree on those variables. Thus all old optima survive, including ties. As Sol noted, each formerly dominated repair has an old nondominated strict dominator by finiteness. The new theory can only remove repairs, so cannot promote that repair. This also works for any restrictions preserved by all original optimal edits on all retained inputs. Allowing restrictions on the edited coordinates without proof fails even for guard a OR b at zero. If editing a costs one byte and b two, forbidding a promotes b.

## Extraction

Retain every unique hard row touching a proposed edit. That alone fails the transfer655 proof on all four theories. Trace the unit reasons for successful conflict checks and for forced signs read by the certificate. Retain their original rows. Greedily try deleting each extra traced row, with a fresh independent verification on the final core. The checker, rather than the heuristics, establishes sufficiency. Related [independent support minimization](https://www.cs.toronto.edu/~meel/Papers/iccad22.pdf) and [projected counting](https://arxiv.org/abs/2305.19212). The protected property here is complete repair retrieval across future constraint systems.

| Interval, layer | Distinct rows | Incident | Core | Single deletions | Joint selection |
|---|---:|---:|---:|---:|---:|
| 16→8 original | 1612 | 35 | 40 | 357 | 653 |
| 16→8 grounded | 2326 | 46 | 54 | 366 | 742 |
| 16→0 original | 2535 | 35 | 42 | 417 | 926 |
| 16→0 grounded | 3672 | 46 | 54 | 570 | 1154 |

For grounded 16→0 the core involves 49 variables. Full trace then trim charges 178293 plus 25338 scans, 206367 reason visits and 51902 plus 42726 packed lanes. Recursive batch deletion with no trace also finds 54 rows in 120 verification attempts with 5499761 scans and 1219503 lanes. Only 52 rows coincide. No minimum claim. The candidate proof is conservative and lookup still requires the promised raw bits.

## Counting actual distinctions

Fix a full model. To violate one optional clause simultaneously turn off all its currently satisfied literals. Discard candidates violating a core row. When the only violated row is the designated one, all other rows may stay fixed. For 570 such clauses the full system admits at least 2^570 distinct nonempty old domains by deletion. More generally draw a conflict when either witness violates the other's row. Select an independent set greedily by minimum degree. Exclude collateral violations and keep all other nonselected rows. Each witness now satisfies the common rows and violates exactly one selectable row. Subsets differing on that index have different domains. This gives at least 2^1154 domains for the last theory after excluding 1953 rows and fixing 511 additional rows beyond the 54 core. Greedy disjoint scopes alone select 345. The full model certifies nonemptiness. domains.log gives the complete witnesses as a base mask and lists of toggles. A missing import from the initial attempt is preserved. Direct exhaustive checks on 443 tiny theories retain identical answers on 6446 old inputs. Next pin structural rows and demand distinguishability using only visible observations.

## Reproduction

Run bash "$E/replay.sh" in the pinned Slot with E here. Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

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

Evidence 360d96149c77e8d1123be4eaf57dcdf49ba51be2ac460375532449183c333bb1.
