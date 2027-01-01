# Atomicity when each changed path is installed once

Same lexical maps as maps245. Private eb16e072a6a1fc08b4b5503402091941593582dd1379ed0862450273096a6ce2. For each of 66 pairs of the donors243 snapshots, switch every changed path directly from its old to its new version, at most once per path. The largest necessary transaction sizes were distributed as follows.

|Size|1|2|3|5|6|8|9|11|16|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Pairs|37|1|1|9|1|1|5|8|3|

Donors 8 to 9 permit 27 steps changing 31 files, the only nontrivial batch being the five of bridge247. All 1964 produced intermediate and final maps passed the tables, with direct lexical checks as well for 0 to 11 and 8 to 9. Pairs 0 to 10, 0 to 11 and 8 to 11 force 16 paths jointly. With repeated edits the universal worst case was five.

Given two legal maps, any forbidden mixed pair old i, new j forces i no later than j. These implications suffice because both endpoints satisfy every binary relation. Take each strongly connected component in topological order as one transaction. All its paths must coincide in time, giving the optimum. This is the closure method of integrity144, related to [Picard and Queyranne](https://publications.polymtl.ca/5993/1/EP-R-79-15_Picard.pdf), here applied to any pair in one precomputed multi-version family. An independent subset recurrence over 2103 small legal endpoint pairs confirmed every optimum.

## Family bound

Build one graph on transitions (path, old value, new value) with distinct values. Direct an arc to another path's transition if both endpoint pairs are allowed and the mixed old/new pair forbidden. Every fixed pair's graph embeds here. Thus each actual mandatory transaction lies within a projected component, counting distinct paths. Across all maps there are 1888 nodes and 43872 arcs. Largest projection 25, down from 40 paths connected by any constraints. Restricting endpoints to the small component of reach246 gives no cycles, proving **any two of its 5272302903999661670400 maps have a one-file route without rewrites**. Within the large component the bound is five. Across components it remains 25.

Sol's ring with 43 legal maps gave upper four but actual one. Every locally allowed pair extends by stars, yet a diagonal blocks the complete all-zero endpoint required by either cycle. Twelve of 70 random cases gave loose bounds beyond the singleton threshold. Local support cannot certify simultaneous realization.

From the assigned Slot set E here and run bash "$E/replay.sh" passing history118 then midpoint174 cache directories. Script stages exercised separately, wrapper syntax checked. Evidence 51116c6639d9a9b27c24fa86a790a9cbc9db93a4ae9acc64c9521ef52d923536. Next close 16–25 by splitting endpoint domains only where predicted cycles depend on incompatible choices.
