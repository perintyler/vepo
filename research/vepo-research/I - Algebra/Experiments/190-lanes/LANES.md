# Merge by independent bounded tables

Let P be a finite job poset, with origins already projected out if appropriate. Encode each ideal exactly into k registers of capacity B each. Register i in a union report must be computable from register i in the two inputs, with an arbitrary fixed local operation. There is no shared decoding step during merge. Unlike classic [timestamping with ordered components](https://personal.utdallas.edu/~neerajm/publications/journals/timestamping.pdf), we require an exact representation of every ideal and allow arbitrary finite component joins.

**Partition theorem.** Such a representation exists exactly when the vertices can be partitioned into k parts whose induced orders each have at most B ideals.

For vertex p take the largest ideal A missing p. The reports of A and A with p added must differ in some register. Join any input with A. If the input lacks p, this gives A. If it contains p, the union contains at least A and p. The register value must therefore differ from that of A by the join order on reachable local states. Thus the register alone determines p in every input. Assign each vertex to one such register. Every induced ideal on a register's vertices is realized by its downward closure. This proves necessity. For sufficiency project each part, rank independently, and tabulate the union of every pair of local ideals.

This forces at least ceil(n/(B−1)) registers for B≥2 because even a chain on m vertices has m+1 ideals. An antichain of size w forces at least ceil(w/floor(log₂ B)). The first bound is attained on chains, the second on antichains. For general inputs the product of local counts must also cover all global ideals.

## Construction

lanes.balance heuristically processes high incomparability degree first. Adding a vertex increases the ideal count by exactly the number of antichains in its incomparable neighbors already in the part. Count these by including or excluding a pivot and memoize. Charge this increment plus an optional load penalty. Registers compiles valid partitions into separate byte tables. A merge checks local ranges and uses one table access per register. The implementation assumes valid global reports from the same codec. It does not detect all impossible combinations of individually valid labels. Rebuilding the global ideal is optional.

Run python3.13 -B -m unittest test_lanes. Enumerated 187 possible union congruences across 11 forward-edge orders through three vertices using their meet-closed systems of maximum class representatives. For each order compared the least common capacity among jointly injective pairs with that over all bipartitions. All agreed, over 3,042 candidate pairs and 283 tested merges.

At d6036f206787580a4b0f6d8548b43e1579589ecf use the same-file order of the 249 atomic jobs, and separately the induced order on the 92 introducing jobs of PROGRESS.

| reported | ideals | flat rank bits | local byte state counts | table bytes |
| --- | ---: | ---: | --- | ---: |
| introducing jobs | 6,832 | 13 | 96, 104, 104 | 30,848 |
| all jobs | 710,848 | 20 | 176, 176, 176, 170, 178 | 153,512 |

Verified all 6,832 projected round trips and 1,000 seeded unions per design. The full pair tables for these two flat ranks would have 46,676,224 and 505,304,879,104 entries respectively. A flat rank can instead be decoded and ranked again. The table comparison measures logical entries only, with no latency claim. Greedy plans used three and five bytes. The two-byte predicted solution for introductions was not found. An exact conditional-count pilot reached its 30,000 transition cap at job index 24. Neither register count is proved minimal here.
