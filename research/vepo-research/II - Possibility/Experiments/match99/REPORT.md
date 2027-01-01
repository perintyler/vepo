# The fifth exact dictionary is strictly larger than the main partition

On the unrestricted 021 binary whole-file product the minimum number of source anchors covering every spelling trace is exactly

    4981996002173290583241391958147465216.

This is 57121744976791228504866816 more than the number of main traces. The other four pairs in lift90 admit a completion of one anchor per main trace. The five minima involve no execution of generated source. On 021 there are 2^151 distinct byte maps with empty representing absence. The common-anchor-per-query baseline needs 2^148 and the static linear design uses 2^123 rows. These are combinatorial storage costs. No claim of observed throughput or compiler behavior.

## Lower bound

Use the exact guarded reach and labels of moment88 and the conditional restriction checked by slice98. Put F=(10,62), M=(104,121,133). For primary A=main and B any of run_cached_build, run_sdk and run_sdk_configured the conditional base C is the 26-literal cube obtained by dropping digit 133 from G in syndrome97. On C, A reads J plus F and B reads K plus 104,133 and also 121 when 133 is one. K is contained in J. J and K vary only with shared base digits S, disjoint from F and M. J includes all C controls. The number of J-cells with J=K is 28560872488395614252433408. In each, four primary traces meet the cell and six secondary traces are confined. Choose one representative of every primary trace from any cover. At least two more rows must lie in each of these disjoint cells. Compare [Hall](https://londmathsoc.onlinelibrary.wiley.com/doi/10.1112/jlms/s1-10.37.26).

## Matching construction

Use the completion of syndrome97 with new coefficient rows from match.json. Where 104 needs filling, add two bits modulo two. Add digit 60 if A saw it, otherwise zero. Add digit 84 if digit 15 is zero, otherwise zero. A always observes 15 and observes 84 when 15 is zero. The new offsets therefore depend only on the primary trace. In every rank requirement involving 104 the offset support is disjoint from the free digits used for that requirement. Thus it adds a constant during each rank argument. All 422 ranks verified. In particular the F restrictions for M are the three different nonzero binary vectors of dimension two. The only possibly uncovered sources are in C with 133 one and the requested triple having the wrong parity.

On C both extra offsets contribute their actual bits. The sum of the three filling forms is a parity L of digits in J, since the F coefficients cancel. Every one of the 20 possible J minus K digits occurs with coefficient one. If a possibly missing trace has K strictly smaller, flip any digit in J minus K. This leaves B unchanged by deterministic replay. It either exits C or toggles L. Either way the same B trace is covered. For equality cells add precisely two rows realizing the two wrong-parity triples with 133 one. The three B roots share the read masks and the same representatives work for all. This meets the lower bound.

Sol match99 initially challenged necessity, then confirmed after accounting for the four already guaranteed traces and flips leaving the conditional cube. Initial direct coefficient adjustment broke 15 requirements. Resynthesizing by assigning the three coupled rows first succeeded with seed 9901, 739 search pivots and 808 validation pivots. Independent span enumeration used 1640 entries. Eight tiny analogues matched exact bipartite matching on 1024 assignments. This is an instance proof. Neither the method nor the representation is asserted universally optimal or efficient.

Private 0b214981bc7f98acf622517dd5e319930f99316d9961f782a2eeeeecb360f25b. 021 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b d6036f206787580a4b0f6d8548b43e1579589ecf. Binary files of tracked Rust under crates, broad transitive function bag lookup by terminal spelling, observed absence. CPython 3.13.12. Evidence d79cf55a0da6702f885c45baced232eb8d2ef4e752b9d850c28d88e58b61deed. Uses slice98 45fa864481d356381fbf7ee776e6e341cc970364f0fa2cbc22b527ad01992443 and syndrome97 f43edfa4908845b547a537046709497c6f22fb3f05be17b08847b97f452d1868. From Slot bash "$E/replay.sh" for match99. Stages exercised separately and wrapper syntax checked.

Next integrate all five exact dictionary verifications from pinned endpoint bytes, with a compact replayable certificate and explicit costs.
