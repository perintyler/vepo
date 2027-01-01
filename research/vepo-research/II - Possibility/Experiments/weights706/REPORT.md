# Arbitrary source priorities select an exact finite antichain

Private 947a63d5516d31927df996e07031ff4fdfc8ec8f5a0798a8a888636d82a00960. Same 24 inputs as reuse705 032fca9cf4367993a77d2ed3b586cba3c72b28e7153b257aec147e21f28a4c1b. Let D be a changed set of occurrence IDs and f the paid physical mismatch count over a feasible pair. For any positive weight per occurrence, minimize path count after optional discounts, weighted sum on D, and f. A pair (D,f) is efficient for some weights iff no different feasible pair (E,g) has E contained in D and g ≤ f.

Necessity uses positive weights and monotone file incidence, as Sol stressed. For sufficiency give every occurrence in D weight one and each other occurrence |D|+1. A potential dominator must be contained in D. Thus this constructive assignment suffices for every discount set. It extends [minimal correction subsets](https://ijcai.org/proceedings/2013/98) with physical cost. For any fixed Hamming cap the surviving sets of interest are its inclusion-minimal feasible supports. Taking all caps and keeping minimum f per D yields the claimed antichain.

Remove path flags and propagate a bitmask of changed observations and a mismatch sum over the shared residual DAG. Distinct byte indicators correspond to disjoint groups of occurrences. Products on independent components have disjoint such groups, preserving strict inclusion under extension. Alternatives combine by union of solutions and reduction. Positive occurrence prices exclude gratuitous indicators. Reachability projection cannot discard a winning effect, since clearing a true charged indicator would strictly improve a winning price. A hard guard on explicit antichains leaves exponential cases open.

Across 24 anchors all 851 retained (D,f) pairs had inclusion-minimal D even ignoring f. The largest was 328 on 16→0 query 5, compared with four possible under fixed byte charges. Compilation used 569 states and 637048 scans, reduction 1406 visits, 8766 summed retained records and 363531 subset comparison slots. 222 direct numeric checks including prescribed favorable scenarios on up to eight repairs per input agreed. Direct solves charged 7129 states and 9572707 scans plus audits. Filtering used 3319221 Pareto comparison slots, so these are different work profiles. No timing benefit inferred.

360 exhaustive tiny instances agreed including three nonminimal supports. A first synthetic example failed. The unobserved old bits could already be true and give a one-mismatch solution. Retain tiny.err and tiny706.py. Repair706 verifies that result then adds two implications pinning them when the visible gate is false. Now changing the gate alone costs three mismatches, changing it and a second observation costs two. Both survive. Eight disjoint binary clauses give 256 effects. Ten reach the 512-effect expansion guard. Replay bash "$E/replay.sh" from the Slot with E here. Next replace explicit antichains by a compressed family with Hamming labels.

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

Evidence 6c129ff6ee4458090a2784865546709f52598c0cc1d59e76c9c5524846ce1a0c.
