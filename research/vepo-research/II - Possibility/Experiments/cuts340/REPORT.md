# Necessary cut capacity for a two-model face

Private 7fd4d25ab25b2e74f9e036c92571d42d78579798f5780d8e9205d9a18ea77c41. Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b to d6036f206787580a4b0f6d8548b43e1579589ecf. From Slot set E here and run bash "$E/replay.sh". Passed.

Following face338 on [well-gradedness](https://arxiv.org/abs/0704.2919), partition D into c≥2 nonempty blocks. At least c active projected clauses must cross between blocks. For each block flip just that block from the first endpoint toward the second. The hybrid must be forbidden. Any clause forbidding it crosses because both endpoints satisfy the clause. One true literal at the start identifies the unique block whose flip could falsify it. This strengthens the single-clause deletion argument as Sol observed. A directed cycle of binary implications attains equality on the singleton partition.

Delete each projected clause in turn, intersect component partitions, then recursively peel and repeat on each block. Every possible D of size at least two survives inside one region. Retaining all clauses even when a common bit might satisfy them only weakens the test. Six cycles and 700 tiny ordered critical pairs passed. This implementation charges 2627422 incidence visits and 63364 peeling literal inspections. Eight regions remain, seven touching just one file and one covering 451 variables on 93 files. This gains little over the initial 95 labels. Next exploit the actual two endpoints to separate conditional cuts inside the large region.

Evidence a9c413a0b412ac8e9f4754c84b20b477a1e5e25e810432c92ac1b33ab9700f40.
