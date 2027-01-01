# Exact inverse on attached images for three directed changes

Private 3e3e846784b1b4a8a987abbfae4c445c8e73196b9bef251f3abbc77da6ee610f. For query 5 on 16→0, take the three directed effects of paired682 with prices (10,2195,14), (11,1960,13), (12,1953,13). Each effect specifies every changed activity ID and its initial sign. Among all B input images a single feasibility test characterizes equality to this entire ideal frontier, including all ties. Use the prescribed image, the 4057 clauses H from glued687 and three extra conditions. ID 206 must be absent, 1125 present and at least one of 1888,1880,1882,1883 absent. Any satisfying old assignment can implement all three effects with the masks printed in main.log excluding 2198.

## Necessity and the gap between feasibility and optimality

Use separate old and final physical variables for each price, signed old and final activity on the union of 17 paid IDs and equal conjunctions elsewhere. Opposite unit signs force 14,13,13 physical mismatches, exhausting the budgets as suggested by Sol. A fixed mask therefore suffices per price. At that mask an untouched conjunction cannot change and a touched unchanged one must be inactive at each endpoint. Substitute each mask through the final clauses and activities and intersect the three formulas on old variables to make H. To establish that the intersection loses no feasible image, start with three independent models linked only by equal activity vectors. Unit propagation, residual clause membership and failed negations imply every row of H on the third model. This check needed 1790814 scan charges and zero overwritten bits.

Of the 63 signs in labels685, H forces all but six immediately. Exactly 14 of their 64 patterns occur by elimination and witness checks. On a sample per pattern only two returned the entire desired priced set. If 206 is active, drop 186 from the 10-path mask to attain at most (9,2149,13). If 1125 is inactive drop 1445 to attain at most (10,1994,13). Cut687 checks every final clause, caller and conservative bill. With those two signs fixed, only the anchor pattern and its variation at 1888 remain.

## Sufficiency and the last exception

At the anchor signs use the relaxation of labels685. At active 1888 that relaxation fails, giving spurious competitors. Split on 1852,1880,1882,1883 and retain these observations in the same 86-variable relaxation with B and F restricted to contained clauses. Branch687 finds nine feasible patterns. Seven yield exactly the three priced effects in the relaxation. In the remaining two, 1880,1882,1883 are all present. If 1852 is absent take the 10-path mask toggled at 1485,1497,2119 for an upper bound of (10,2253,13). If present toggle only 1485,1497 for (9,2106,12). Neither bound is weakly dominated by any target, so some efficient result must escape. Conversely every successful relaxation contains the full lifts at equal prices. Positive bytes on every charged change ensure that any further efficient effect in the full problem projects to the same price and changed IDs or is strictly dominated by a known lift.

The active 1888 example differs from the anchor by three observed IDs. Thus the 63-sign minimum for a fixed relaxation need not give 63 necessary signs for recognition. This synthesis combines [projected reasoning](https://arxiv.org/pdf/2305.19212) and the local competitor argument of maximal678. It assumes directed changes and the specific source model. No time comparison. Replay bash "$E/replay.sh" from the Slot with E here. Input recognize686 0f8edfa664add48cf0cdcc8d9951ead0c2cee4bfb979d13b195cb78f764c2bbd. Next test if all directions follow.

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

Evidence 683c9523fb787fad27fed2368f132c2fd6e045265ecf17e6abb0fc0706e283dd.
