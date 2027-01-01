# Minimum whole-file transfer for exact target trace service

Assume both endpoint projections are available locally. At each path choose either local version or the whole target blob at its raw length. Deletion costs zero. Require one common mixture matching the target spelling traces of a batch of target-declared CLI-called names, as in presence166. No further lexical constraints. This is an optimistic source transfer model with a known manifest and dependency index. The planning phase actually reads all three snapshots. Bytes exclude that phase, transport overhead, metadata, cross-path deduplication and compression. No execution or observed demand model.

|Triple|Roots|All new target content at corresponding paths|Full-demand optimum|Best fixed endpoint with corrections|Mean single query|First size reaching half full cost in expectation|
|---|---:|---:|---:|---:|---:|---:|
|021|777|1313633|1097187|1104981|599587.486|1|
|604|466|1949001|1641020|1730406|248846.830|14|
|513|480|1728465|1262127|1309515|293732.885|39|

Savings vs best corrected single endpoint at full demand were just 0.71%, 5.17%, 3.62%, below forecast. Two of three half-cost thresholds exceed ten. A coherent mixture can cost strictly more than the union of per-root forced target fetches. Mean excess is highest for 513 at size 181, 166256.742 bytes. At full demand excess is zero for 021 and 604, 90833 for 513.

In contrast to [dependency closure deployment](https://dspace.library.uu.nl/bitstream/handle/1874/18006/dolstra_04_nix_a_safe.pdf#page=10), each path has alternatives and only the observed answers need match. Propagate sets of requesting names through the target call graph to fixed point. For each path collect rejection sets A,B of roots whose traversal requires at least one local answer different from the first or second local blob, respectively. For batch S the minimum cost charges exactly paths meeting S on both rejection sets. Necessity follows from equality of every queried answer on the target trace. Sufficiency follows by choosing any surviving local arm and using target where neither survives. Deterministic traversal then takes the same steps even with cycles. There is no coupling between path choices beyond this shared batch.

Among all k-subsets, a path is charged C(n,k)−C(n−|A|,k)−C(n−|B|,k)+C(n−|A∪B|,k) times. Aggregate coefficients by upper index before transformation. Dividing by C(n,k) gives the exact mean, summing rank totals and dividing by 2^n gives the fair independent mean. Those means are approximately 1093261,1584049,1176431. Sol coherence167 independently derived the formula and the disjoint singleton obstruction. Tiny checks covered 1290 workloads and 93030 arm assignments. Actual mixed-graph checks on 18 masks per triple include both extremes. Discovery charged 28564,12842,12669 propagation steps in addition to parser work. Just 17,23,14 positive path terms remain, of which only 1,4,4 have incomparable rejection sets. Next compute every optimal batch cardinality and characterize the full cost distribution.

Private 05a96788803cfc321f71cb1e9a7abbc9392f0c365551afa84f50838f9fa0777a, exact Git triples in tracefit164. CPython 3.13.12 from Slot bash "$E/replay.sh" passing obligations11 and search14 caches. Stages exercised separately and syntax checked. Evidence f169ad1d0b28791e6f2e378b7c7b7e71bf8b5e3c1c417dd7327a709a161dff60.
