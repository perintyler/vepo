# Addressing a minimum dictionary and certifying its worst query

Each query selects either endpoint's bytes independently at every differing Rust file under crates, then asks for a transitive lookup by function spelling. Missing equals empty. A lookup reveals per-file bags of function bytes including multiplicity and absence, following recognized terminal call spellings transitively. Recovery is retained. Equal bags have identical outgoing names as checked. These traces do not imply binding, execution or buildability.

A dictionary contains whole source masks. For every source and every root it must include a mask with the same lookup trace. Different roots of one source may use different entries. We give random access and an exact worst-case address count for one certified router on five overlapping pairs. The minimum possible worst-case count across routers is open.

|Pair|File bits|Bits to match all roots jointly|Minimum dictionary size|Maximum addresses used|
|---|---:|---:|---:|---:|
|021|151|148|4981996002173290583241391958147465216|13|
|402|46|46|377957122048|7|
|513|56|56|318583494148096|10|
|604|80|80|78446527034305353351168|12|
|615|73|73|815715053746721390592|10|

## Certificate

Each local lookup reveals a fixed subset of file bits. Calls are guarded by literals of revealed bits. Compile read predicates by diagram reachability. A trace revealing w bits is precisely a subcube fixing those bits, by replay. The uniform mean of 2^w counts traces. The portable100 proof lower bounds dictionary size by the main trace count, plus a deficit in 021. It supplies a representative per main trace by filling unseen bits with parities of always-read bits and two conditional offsets in 021. For each secondary lookup it checks the rank of the equations on bits invisible to that lookup after conditioning. The special 021 case has disjoint cells with four main traces and six confined secondary traces. Two extra entries per cell attain the deficit. See research/possibility/DICTIONARIES.md for the full proof.

Zero every unobserved digit of a main trace. A label occurs exactly when every set bit is read. Intersect these implications and count suffixes, correcting for skipped variables. Rank by adding the size of each skipped zero branch. Decode by the inverse comparison, then fill. Append the equality-cell labels with a final choice of two rows. This adapts [decision diagram configuration counting](https://link.springer.com/article/10.1007/s10664-022-10265-9) to a quotient whose read set varies with the input.

Retain the proof's elimination steps. For each root solve for a correction on invisible digits making the main representative agree on all potentially missing digits. Adjust and rank. For the exceptional case solve a proper subset, use parity, flip a base digit once, or use the appended rows as in NAVIGATION.md. This yields direct routing without walking the graph online. Equal traces can still use different addresses.

Fix controls and normalization digit. Different ordinary addresses require distinct correction masks. One schedule returns one mask for the common input. Choosing a schedule per distinct address therefore gives a matching, as checked independently by Sol navigate105. No injectivity of the projection is needed. Enumerate each schedule on its own local disagreement digits, at most nine. Normalization adds the digit and its column to the common disagreement vector. Offset independence is checked. Use [matching](https://londmathsoc.onlinelibrary.wiley.com/doi/10.1112/jlms/s1-10.37.26) as an upper bound, plus one per exceptional root. If loose, split a common disagreement bit and prove both branches. Two schedules with the same binary response show why matching alone can overstate the joint count. Splitting can be exponential. Route all roots at a supplied attaining input and independently propagate required masks on the concrete graph. Decode and check each address. These steps certify both bounds.

## Replay

Private 69ecd2b1b324aaa681e0ab85b71843987b09b85fa6fd8285f4407db5ad69f750 guarded from 741f09f6b55e58678d97dc89de4883421407960f1699ef3709d1578fc02e5837, op 3234, base d6036f206787580a4b0f6d8548b43e1579589ecf. Verified all eight changed paths via MCP and CLI exact reads, named Slot sync, log and nonexecutable disk bytes. CLI and MCP clean 2bb27f6, upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c and PR73 525bb7d41dd6ce97710304d7ec1aea943620d320. From the Slot with trusted cached parser dependencies and cc use python3.13 -B research/possibility/route_dictionary.py --verify-all. Compare routing_counts.json. Or bash "$E/replay.sh" for navigate105. Stages exercised separately and wrapper syntax checked. CPython 3.13.12. Evidence ae974dabc814e7e3db76a33d55bfa5c52d01c0eaed9bcd563f0cf46b1b476182.

    021 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b d6036f206787580a4b0f6d8548b43e1579589ecf
    604 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
    513 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    615 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    402 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b

First cached trial stopped on adding a parser string via Counter. Corrected aggregation. Second reproduced dictionary_counts.json using the same parsed graphs, tested CLI operations and matched fresh CLI replay exactly. Fresh replay read six pins via 577 source commands. 745 nonempty projections plus controls, 118 flagged, 10367 roots, 25287 diagram nodes including terminal copies, 2731420 graph edge visits, 67290 plan entries, 644 matching states, 61562 table entries inspected and 146630 augment visits. Verification costs given certificates, excluding earlier discovery and witness search. These are represented possibilities and bounded operations, with no timing or measured build savings. Bad cyclic fixture made the secondary distinguish four traces against three primary, correctly rejected. Kept as negative. 81 Python tests passed. Scoped configured check passed formatting only with host Cargo.lock warning, no Clippy or Rust tests. Earlier unscoped nested lease failures remain separate.

Next combine obligations of several roots to minimize distinct addresses at fixed dictionary.
