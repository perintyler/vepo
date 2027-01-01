# The procedure transfers, the mandatory paths change

Private 73f234bdf9d61ac24e499df73b5316f19b879db230c1df6f64981526923d7740. Full Git IDs in main.log. First-parent offsets relative to d6036f206787580a4b0f6d8548b43e1579589ecf. A uses transfer139 endpoints 222,217,198,193,174,169,150,145,126,121. B uses midpoint174 offsets 232,208,184,160,136,112. C is their ordered union. All 16 snapshots differ from the twelve donors of donors243 by Git ID.

|Library|Distinct legal maps|Binary products|Index edges|Worst direct among donors|Universal capacity with detours|Max extra writes at that capacity|Sufficient paths|
|---|---:|---:|---:|---:|---:|---:|---:|
|A|17851285684911071232000|171|1294|9|5|3|4|
|B|2926419752635084800000|244|1133|12|5|2|2|
|C|3471468414753858276320870400|256|4006|14|3|4|4|

All three have exactly two connected components under single-path moves. Arc filtering and folding certified both sides. Max projected internal transition SCC bounds were 2,3,3 respectively, so a crossing at the disjoint-domain lower bound gives a universal route limit. Each library admitted a crossing selector attaining the local price minima in pivot261. A required a split on path 20. B and C worked without a pivot. All compatible local combinations checked directly. For B and C the histogram computation partitions the destination on path zero for counting convenience. A separate unpartitioned cost-table check confirms path zero is unnecessary. Every reported maximum extra write count has positive exact mass. The same [AND/OR method](https://arxiv.org/pdf/1401.3448) counts distinct maps and the projected signatures. Discovery scans 7670357,5690521,11666140 bytes respectively. All donor schedules were checked against the derived tables.

Three mandatory paths are common, lib.rs under vepo-direct and vfs_engine.rs and vfs_server.rs under vepo-project. The two additional ones for A are direct query_plan.rs and vsym2.rs. For B they are core cas.rs and store.rs. Neither extra pair is compulsory in C. This compares fully rederived systems. Sol stressed that the snapshots share ancestry, C reuses A and B and these are observations under a fixed extraction procedure. No claim about correctness under a held-out semantic oracle. The only implementation adjustment expanded zero cost vector storage from twelve to sixteen entries.

From Slot set E here and run bash "$E/replay.sh" passing transfer139 and midpoint174 cache directories. Stages run separately and wrapper syntax checked. Evidence 723cf633406c67dd64d66fb5991cb0863414109efe84fb1fe958e64a2f11e4ab. Next disentangle new choices from changes in inferred constraints when libraries combine.
