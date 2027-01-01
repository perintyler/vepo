# A two-part-per-billion upper bound

Write L=4981996002116168838264600729642598400 for the trace count of main on whole-file pair 021, broad lookup model. The minimum nonempty all-root dictionary satisfying every query obeys

    L + 2^83 ≤ D(0) ≤ L + 2^93.

The lower is deficit96. The upper below uses projections of a single residual predicate, improving the prior 2^123. All three hard roots share the same 121-file possible support P, exceptional triple M=(104,121,133), free digits F=(10,62), and simultaneous exception event G in the hard cells. The roots are run_cached_build, run_sdk and run_sdk_configured. G fixes 27 bits in P, including 133=1, and leaves 104 free. See check.log.

## Proof

Use controls95 with the additional three requirements that each pair of the three missing digits has independent coefficient rows restricted to F. All 422 requirements hold together. Keep the same one linear completion per main trace. In the hard control cells no normalization is applied. Each of the three exception predicates is independent of F, checked from its diagram. Varying F while keeping all other input bits fixed preserves the secondary trace. Up to two exceptions can always be filled. When all three occur the possible triple of fill values is precisely the affine plane with the prescribed parity, since the three restricted rows are all nonzero and distinct. Thus only sources satisfying G with mismatched parity can require more anchors.

All parity terms lie in P, and digit 104 participates with coefficient one because it cannot be an always-main digit. Exactly half the 2^94 remaining P assignments fail parity. Take one extension of each. Each covers all three roots on its P assignment. Sol syndrome97 confirmed the projection argument even when membership in the residual event depends on unread digits. Compare [variable strength covering arrays](https://arxiv.org/abs/1901.05386). This is an upper bound on whole anchors under a syntax abstraction, without materializing or timing those anchors.

Independent span enumeration verified all 422 conditions, a cube check verified G and tiny controls tested all offsets and subsets. Construction used seed 9502, 269905 reach visits and 1645 rank pivots including recheck. Initial import selected an unrelated research module of the same name, fixed by using a uniquely named copy of controls95/rank.py. No changes to the Slot. Private 0b214981bc7f98acf622517dd5e319930f99316d9961f782a2eeeeecb360f25b. 021 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b d6036f206787580a4b0f6d8548b43e1579589ecf. CPython 3.13.12. From Slot bash "$E/replay.sh" for syndrome97. Stages exercised separately and wrapper syntax checked. Evidence f43edfa4908845b547a537046709497c6f22fb3f05be17b08847b97f452d1868.

Next consider the stricter necessary condition that an entire secondary trace fiber must lie in the residual event for any anchor to be missing. Compare to the local Hall obstruction.
