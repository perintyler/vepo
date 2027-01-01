# A private optimizer with independently replayable cumulative proofs

Private 5259ab43cbabd393fcb8037434956961109f518c4e2f6922202ac5fd3cb3ecd9 based on cdfa4edd1ee8c94cce8c69b2a26990f98805c1b24fa6a9b64a47c9fa0f59a55d, Git d6036f206787580a4b0f6d8548b43e1579589ecf. Guarded six-file creation op 3271. Named Slot sync, log, explicit full-ID MCP and CLI reads, disk comparison and nonexecutable modes verified. CLI and active MCP clean 2bb27f6 tracked upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR73 525bb7d41dd6ce97710304d7ec1aea943620d320. No owner edits or publication.

The five pinned Vepo pairs now have an end-to-end path from actual Rust projections to a file import order with certified minimum peak and, among those orders, certified minimum cumulative misses. Both objectives refer to exact equality to either endpoint under the spelling observation of MIGRATION.md. There is no build or behavior implication.

|Pair|Peak|Initial total|Minimum|Search table states|Replay table states|
|---|---:|---:|---:|---:|---:|
|402|1326|30415|27733|112|96|
|513|1142|30586|24630|3332|172|
|604|1259|43773|39138|9660|1498|
|615|1155|37702|33302|6536|1522|
|021|2317|197587|161967|4788|420|

## Principle

Use the verified peak certificate to partition by the subset immediately before the last critical file. Propagate forced memberships and enumerate remaining choices. Drop optional zero-marginal files at the beginning. Reverse suffixes by swapping endpoints. For large predecessor sets prove the shifted outsider-first exchange of separate135 by a lower support line on the most frequent old support. For each remaining subproblem derive ordered blocks using a lower convex hull of a greedy order. Improve the hull by exposing violating subsets. Verify nondecreasing slopes and each subset chord locally, independently of discovery. Relative to [submodular scheduling](https://arxiv.org/abs/1607.07598), cert137's residual argument applies here to signed increments. The cost on a set is bounded below by the sum of local increments in full earlier-block contexts by diminishing returns. Each increment decomposes into a slope times size plus a nonnegative residual vanishing at empty and full. Grouping stably minimizes the modular sum and incurs each nonzero residual once. Hence unrestricted cumulative cost is solved by local subset optimization. An independent witness reaches this bound at the certified peak. See CUMULATIVE.md for the exchange, checks and limits. Sol engine138 distinguished a full activation entering all nonempty prefixes from a full reward entering only at the terminal. Tested both restoration errors.

## Controls

No optimum orders supplied on fresh sources. All five matched total136 and the repeated insertion baseline from area131, with the added lower proof. On six earlier frozen histories with supplied peak certificates, reproduced all minima, improving three insertion totals. These are development cases. The 151! permutation family required 32 boundary choices after three neutral optional files. Synthesis across five pairs used 19840827 charged score terms, 8410855 projection terms, 2281433 seed terms, 306732 table updates and 24428 table states. Replay used 3010868, 1504150, zero, 36672 and 3708 respectively. Separate peak verifier plus boundary work was 3878396 in synthesis and 2289510 in replay. Initial peak construction took 1306236. Interpreter costs excluded. No time claim.

On 108 random tiny endpoint-mask cases (13801), the starting scheduler left 70 peak gaps. All 38 certifiable cases matched exhaustive lexicographic optima. Fresh CLI output matched cached synthesis byte for byte across six pins, and checker-only replay passed. 104 Python tests passed. Configured check scoped to six changed paths passed formatting with host lockfile warning. It ran no Rust tests or Clippy. Earlier unscoped nested lease failures remain separate.

From Slot with the pinned cached parser dependencies, run python3.13 -B research/possibility/cumulative.py --all and supply saved JSON via --check. Or bash "$E/replay.sh" for engine138. CPython 3.13.12, stages run separately, wrapper syntax checked. Evidence 0db7e126f4339ee7082f14d84e6098283ee681318581d1a69042b66231584203. Next measure prospective transfer and failure modes on fresh historical pairs before further adaptation.

    021 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b d6036f206787580a4b0f6d8548b43e1579589ecf
    604 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
    513 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    615 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    402 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
