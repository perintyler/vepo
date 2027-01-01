# Keep products recursively and decide visible changes before hidden choices

Private 8857b7ce8b823150d1edc4468ffb4f592d460021de19eebb8b8991b6627d2155, intent718 dc79c3dbe54a0c2f291e0275f3219158d6dc480068b76f2349c2a6d341a3f7e3. The gain was modest. Choosing the flag with the most frequent neighbor solved 15/24 historical samples. Choosing the most frequent flag alone solved 14. The prior ordered representation with separate top products solved 14. All three missed both constructed cases. On double the adjacent-degree circuit hit the 2M cell guard after 861 residuals. The simple policy reached depth 400. Projected choices delay some cheap splits.

## Circuit

Follow the protected-variable priority strategy of dSharpP described in [Lagniez and Marquis](https://www.cril.univ-artois.fr/~marquis/lagniez-marquis-aaai19.pdf), with dynamic products as in [decision DNNF](https://www.ijcai.org/proceedings/2017/93). Here each projected answer carries its minimum fee over two physical representatives. Unit assignments emit true flags and physical fees once. While a component has a visible flag, decide a visible flag. Alternatives are disjoint by that flag. After separation each child optimizes independent hidden choices. With no flags minimize fees, retaining only one solution on ties. Any unconstrained flip can be cleared and no free visible flag can disappear because exact equivalence bits are distinct, per intent718.

Each node stores the union of its possible changed IDs. A requirement outside the root domain fails. At OR eliminate an alternative missing any required ID in the parent domain. At a product the child domains are disjoint and therefore restrictions split. Reject leaves containing protected flags. This handles Sol's example x or ¬y when y is required but x=false already removed y before its decision. The union mask on an alternative is an upper bound on changes after conditioning. Subsequent recursive checks supply exactness.

Track count, sum of per-effect fees, least fee and count attaining least fee. For disjoint decisions add counts and sums, take minima and sum winning counts. For products multiply counts, use the product rule for sums, add minima and multiply winning counts. Total work per query is linear in circuit arcs up to mask and integer costs. Compilation or the numbers of residuals can still be exponential.

## Evidence

195 signed requests on completed instances, 149 feasible. Independent pinned antichains agreed on feasibility and minimum fee. On 182 of those requests a full ordered projection also agreed on counts, sums and minimum ties. 400 exhaustive tiny cases check 4000 masks again. At (16,0) sample 9 the circuit used 2318 nodes, 5962 fields and 263102 state cells for about 4.1641 × 10^195 effects. Minimum 117 switches, 96 distinct minimizers. For the 15 successful cases the circuit scanned 10430046 literals during compilation plus 808262 query field visits compared with 3574895 scans across direct antichain solves for the smaller output. Their work differs and compiling every effect is expensive at this reuse. No timing or projection to harder cases.

Replay bash "$E/replay.sh" with E here. Next measure the actual boundary width after replacing hidden switches equivalent to projected flags, then try eliminating the remaining hidden bits by min-sum before counting visible outputs.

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

Evidence ffdc09ca3645caf0a1b9cccc38d689f63234664f27eed8efa1237806f35b43e0.
