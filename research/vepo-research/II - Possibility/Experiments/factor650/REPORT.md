# Counted repair diagrams with shared files

Private 2dfc8658b16c7eb98994bafdddcc371ac2f2505780fa79af347a067b42f1387a. Same F,G,D,K inputs and cost triples as conflicts649. Given a trusted old assignment of the hard formula, compute the entire nondominated frontier, count all edit masks for each triple and select a mask at a requested zero-based rank. Distinct hidden edits are distinct masks. Selection order follows ordered incoming arcs. The result does not count distinct file images.

## Decomposition and proof

Propagate hard units common to both sides. Join variables that co-occur in any residual hard clause, new guard, caller conjunction or chunk conjunction. Each feasibility condition and occurrence is now internal to one component. Keep guard-free components unchanged. This strictly saves toggles if any were changed, cannot increase bytes and cannot add a changed path. A completely false guard makes repair impossible. Path identities may span components. Sol's example has old 000, guards a OR b and c, two bytes of a on P and one each of b and c on both Q and R. Locally a dominates b. Globally bc dominates ac. Moving a to Q produces a global tie.

Within each component, use conflicts649 with lower and upper cost bounds expressed as toggles, number of private paths, bytes and set of shared paths. Require coordinatewise improvement with inclusion on the last. For any continuation outside, union with the same set of external paths preserves the weak bound. Only strict improvement in one of the first three coordinates allows dropping even the mandatory edit. A proper extension still loses on toggles on equality. This preserves all globally nondominated choices by replacing only one component at a time.

At query time, locally check the retained masks against the given old input. Process components in order. Record which already changed paths still occur in future components. Charge a path when its final component is processed. For the same boundary subset future costs are identical given identical suffix masks. Hence strict Pareto dominance on accumulated charges excludes all suffixes, and equal triples can share a node. Count incoming predecessor ways, one arc for each local mask. Since the partition is disjoint and local masks are distinct each complete path denotes a different global mask. Subtract predecessor counts to select by rank until the unique source. Related [multiobjective network optimization](https://arxiv.org/abs/1802.08637) and [project-join planning](https://arxiv.org/abs/2008.08748). The added specialization is the conjunction-based universal pruning ahead of the network and treatment of repeated file identities across unknown old models.

With n switches and m paths, at most (n+1)(m+1) triples per boundary survive, since only one byte value can win per first-two pair. For h path identities crossing a cut there are at most 2^h possible boundary subsets. Arc work per stage is bounded by live entries times local candidates, plus filtering, quadratic here per group before pruning. Counts can require O(n) bits. Local compilation still depends exponentially on the worst coupled component. The ten-guard cap applies inside one component.

## Measurements

For every assignment in every historical theory, the product of local candidate counts is bounded above by two, including all ties. Both 24→16 theories have bound one. In each other theory two is attained on at least one witness. Grounded 16→0 splits into a 1601-variable component with two guards and three separate pairs. Against the whole-model hybrid in conflicts649, 297 visited states become 20, and 1,841,791 lane charges become 45,958. Grounded 8→0 stays one coupled group for its six guards, with the same 127 states. No timing comparison. All 151 witnesses agree with strict649 masks and pareto647 costs, one mask per returned triple observed. All 19132 seeded small queries and every rank of their 17581 masks agree with exhaustive search. Sol controls pass.

For 1000 independent pairs with a single shared path, starting all off, one triple (1000,1,1000) has 2^1000 masks. The network used 1000 new nodes plus the source, 2000 arcs and one live boundary subset. Four ranks checked including endpoints. For two copies of 14 pairs with path identities shared between corresponding choices, the number of optimal masks is 16384. Processing a whole copy first takes 98298 arc visits and 16384 peak subsets. Interleaving matching pairs takes 84 and two. This is a real operation difference on the designed family, independent of the represented count. The implementation still rescans large local theories on each query. Next minimize how much of the old state the compiler must read.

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

Evidence 27a4053deea4e2befa343ae725f706c2850495d01237707364240a386c154247.
