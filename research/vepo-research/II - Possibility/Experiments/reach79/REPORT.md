# Count transitive lookup traces by observable partitions

On the 2028876595200-map product of dispatch75, the broad all-spellings lookup rooted at run_cli has exactly **116121600** distinct transitive traces. The unambiguous-only version has **80640**. Both predictions held. This observation follows lexical names through function bodies including local file calls and cycles. It does not resolve Rust dispatch, detect data flow or predict tests. The direct caller-only 2016 witness result in cover78 has a different observation.

Private 47650ffd9df5d5892f7174117123b3fcc514c5cfbd9752b462e9d043ec575ddb. Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b + d6036f206787580a4b0f6d8548b43e1579589ecf → 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94. Input nested77 9d6362bd9dcead6a7c1c8b7fb55399dd74f9703937f5f2896c674a95f8cd6c48. A query starts at a possible function name, retrieves exact byte bags at every path and follows all recognized calls from those bodies until closed. Excluded names contribute no further lookups. Empty answers are trace values. Unlike the richer dependencies in [Horwitz, Reps and Binkley](https://cs.odu.edu/~cmo/classes/old/cs791sp05/readings/HorwitzRepsBinkley90.pdf), this is a deterministic syntax observer over a family.

|Maximum possible provider paths|Roots|Largest trace count|Sum of per-root counts|Static bag upper sum|
|---|---:|---:|---:|---:|
|1 and unique|2628|80640|85541|85541|
|2|2758|2150400|3079316|3079316|
|4|2798|7526400|21489610|21495907|
|8|2824|77414400|374166290|374367887|
|16|2827|77414400|379421264|379622861|
|All|2831|116121600|588122134|588424531|

Each maximum is attained at run_cli. Static reachable whole-file counts there are 2415329280 in the unique arm and 2028876595200 in the broad arm. A stronger static baseline projects bags only. It is already remarkably close and exact at both maxima. It overcounts layer_attr at full scope by 120960 versus 60481. Counts here are possible observations, excluding cost of discovering the graph and reading source.

## Proof

At each name intersect outgoing names over alternatives separately per file and union across paths. Every edge so obtained is guaranteed. Conversely, if no file guarantees an edge, independence realizes a simultaneous omission. Union gives possible edges. Close both graphs transitively, allowing unattainable paths in the latter. Every trace includes its mandatory projection. Its possible projection determines all lookups and therefore the trace. Multiply each file's number of distinct bag vectors on either closure to get lower and upper bounds. Each tuple is realized. Sol reach79 checked the sandwich independently.

If the products agree, the exact trace partition equals both projection partitions by refinement on a finite domain. Otherwise some mandatory name has an optional edge leaving the mandatory closure. Split a file whose returned bag determines its variable contribution to those edges by that contribution. Each child retains a product and has disjoint observable traces because the mandatory lookup reveals the splitting value. Recurse until equal. Finite domains ensure termination, though exponential cases remain. Precompute mandatory and possible SCC reachability with bitsets. Within children saturate newly available endpoint edges and static mandatory closures.

Only three broad roots had unequal initial bounds. 2024 memo states in that arm, 33944 graph vertex and edge charges, 15000 file-vector cells, 12298 closure expansions. Initial whole-file baseline had a bitmask versus cardinality error. Corrected the source, reran and verified all bag and exact columns unchanged. On 54 roots an independent graph traversal verified bounds. Tested 162 concrete trace lengths. Seed 7901, 500 tiny graphs, 24841 exhaustive probes. A cycle in valid.py realizes lower 2, exact 3 and upper 4.

From Slot run bash "$E/replay.sh" with E naming reach79 and optional obligations11 cache. CPython 3.13.12, individual steps run, wrapper syntax checked, evidence 3ccc9b4215be82d1cb136d7141e0ada7e9d5e79f1fca45ccaa3fff9a31de26c7. Next construct a symbolic cover of all roots simultaneously at the largest single-root lower bound.
