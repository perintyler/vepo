# Exactly two connected components under legal single-file moves

Private eb16e072a6a1fc08b4b5503402091941593582dd1379ed0862450273096a6ce2. Same twelve donors numbered from zero in donors243/shape.log. Same missing-as-empty lexical rule and distinct byte maps as maps245. One move replaces one path by any other donor version of that path with the resulting map still legal. No compilation guarantee.

|Donors|Maps|Folds to one point|Upper bound on moves between any two members|
|---|---:|---:|---:|
|0 through 8|5272302903999661670400|172|344|
|9 through 11|32457001796558807629824000|192|384|

For each pair constraint view allowed version pairs as edges in a bipartite graph. A one-file move preserves the connected component of each edge because at least one endpoint stays fixed. Split one path by any such component and its complement, filter by arc consistency, and repeat inside each part. Induction shows that no move crosses boxes. We obtained only two nonempty boxes. Use maps245's circuit with forbidden labels zeroed to count each box exactly. Counts sum to 32462274099462807291494400.

Within each box remove a value if all its allowed neighbor sets restricted to current domains are contained in those of another value on its path. Every legal map either remains or takes one move to its image. Composing these folds connects every map to the final singleton, which passed the original constraints. Reverse the moves for the other member. Together with the separation argument this proves the table. Discovery used 10016646 bytes. In addition to 4488 stored decision edges, the work included 13464 tally edge visits, 7494 growth charges and 5200 fold charges. No enumeration of the historical family.

The basis is [dismantling of relational structures](https://arxiv.org/pdf/1901.04398), applied here to path-specific restricted domains after an invariant split and combined with exact byte counts. This gives sufficient connectivity certificates. Sol's unequal three-color edge has one component and no possible fold. Its triangle has six components and identical local pair relations. Both abstained. On 120 seeded tiny systems, 981 solutions formed 137 components in 129 nonempty boxes. 111 boxes certified and the remainder abstained. All folds and partitions checked against explicit reachability. Four disjoint equalities required 16 boxes, giving an exponential family. Four independent ternary paths used one.

From the assigned Slot set E here and run bash "$E/replay.sh" passing history118 and midpoint174 cache directories. Stages run separately, wrapper syntax checked. Evidence 4e68721f35004a2cbe019f1aa10495717e83dd31a19a459e5ed94e9f8a34d06f. Next find the minimum simultaneous transaction between these components and count all shortest crossings.
