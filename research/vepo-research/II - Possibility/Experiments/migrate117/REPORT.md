# Checkable file orders from the actual endpoints

Change each differing Rust file under crates once from old bytes to new, with empty for absence. Which order minimizes the peak number of spelling lookups matching neither endpoint? The saved CLI synthesizes a permutation and a lower-bound certificate from the two projections. A separate checker verifies them using the same observed endpoint masks. It needs no frontier, order heuristic or supplied target sizes.

|Pair|Files|Order space|Sorted peak|Optimal peak|
|---|---:|---:|---:|---:|
|021|151|151!|2461|2317|
|402|46|46!|1467|1326|
|513|56|56!|1342|1142|
|604|80|80!|1467|1259|
|615|73|73!|1342|1155|

The lookup follows call spellings transitively, recording per-file bags of complete function bytes, duplicates and absence including parser recovery. No binding, compilation, execution or time claims. The cached endpoints remain fixed and no intermediate results are added. A file migration may pass through invalid sources. Counts of orders or represented states do not measure work saved.

## Proof

Deterministic adaptive replay gives exact equality to the old trace iff the selected new files avoid its old read mask. New trace equality requires containing its new read mask. Hence the miss indicator is a [directed hypergraph cut](https://arxiv.org/abs/2001.02817). Peak minimization includes ordinary [cutwidth](https://arxiv.org/abs/1606.05975) via identical two-file masks at both endpoints.

Try reverse greedy and repairs at difficult prefixes. The checker recomputes every cost under a validated permutation, with concrete guarded closure at one peak. For any nonempty set C of files, immediately before completing C exactly one file b of C is old. For each possible b count roots directly forced to miss. Add disjoint pairs of remaining roots linked via a free bit. One root must miss if that bit is old, the other if new. Require the lower bound for every b. Five such pairs in total close the five instances. See MIGRATION.md. Sol migrate117 emphasized checking all b, including those outside the chosen order's critical step. Added tamper tests including a reused-root example adapted to valid intersecting endpoint masks. Tests include 84 random small graphs solved exactly by subset DP with direct closure (11701). Short paths can leave gaps as documented in layout116.

A strong best-insertion baseline from reverse greedy matched every peak within one round on these development cases (layout116). Our incremental evidence is the proof and the direct implementation rather than superiority on peak quality. Even computing all cardinality optima gave strictly weaker lower bounds (bucket114). The histories overlap.

## Replay and costs

Private d6a0cd113686d9f0a8a4b80917106d342a9be59805e291381198358e61a93241 guarded from 47e5dd96b54a3d92947a6ecb597840dc2498b267b0995fe217a8bc457dec7d5e on Git d6036f206787580a4b0f6d8548b43e1579589ecf, op 3248. Six new files checked by full-ID MCP reads, named Slot sync, log, CLI and disk bytes and nonexecutable modes. CLI and MCP clean 2bb27f6 matched upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c. PR73 525bb7d41dd6ce97710304d7ec1aea943620d320.

From Slot python3.13 -B research/possibility/migration.py --all --check research/possibility/migration_plans.json with cached trusted parser crates and cc. Omit --check and its argument to synthesize and check. Or bash "$E/replay.sh" for migrate117. CPython 3.13.12, stages run separately and wrapper syntax checked. Two cached trials including checker-only replay, fresh synthesis replay byte identical across all paths and work fields. Six pins, 577 Vepo source commands. 745 nonempty projections plus controls, 118 flagged. 10367 roots, 857693 graph visits. 2895122 charged operations in synthesis and checking, comprising 932522 prefix and 656364 lower checks, 665393 cut probes, 433574 delta terms and 207269 score terms. These counts exclude interpreter overhead. 93 Python tests passed, scoped configured formatting only passed with host Cargo.lock warning and no Clippy or Rust tests. Earlier unscoped nested lease failures remain separate. Evidence e312aae43d27ad40d3843a93aca4651fb1b6be670c11efcafc2bef17aacd504f.

    021 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b d6036f206787580a4b0f6d8548b43e1579589ecf
    604 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
    513 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    615 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    402 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b

Next freeze the procedure and evaluate disjoint earlier first-parent endpoints for evidence beyond this development set.
