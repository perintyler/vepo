# Exactly which blocks can be pinned by a common clamp?

A service assigns a modular gain F to legal ideals, as in switch226. On a fixed interval of ideals [a,b], map each ideal x to (x∪a)∩b. Call this safe when it weakly improves every service on every x. Applying it everywhere cannot increase any weighted Hamming transition on any graph because it only replaces selected coordinates by constants. This gives a simultaneous weakly improving map in the sense of [Shekhovtsov 2014](https://openaccess.thecvf.com/content_cvpr_2014/papers/Shekhovtsov_Maximum_Persistency_in_2014_CVPR_paper.pdf). The specialization here computes a common optimum among clamp maps for a family of modular objectives on one implication order.

## Proof

Safety requires that a maximize every F below a and b maximize every F above b, by testing those two regions. Conversely joining a has increment F(a)−F(x∩a), nonnegative by the first condition. Meeting b has increment F(b)−F(x∪b), nonnegative by the second. Either step alone is safe.

Start L at top. Cycle through F replacing L by the greatest maximizer under L. Any eligible a below the previous L remains below the new L. Indeed joining a to the greatest maximizer cannot reduce its gain or violate the old bound. Modularity closes the set of maximizers under unions and intersections. Break integer ties by maximizing cardinality after scaling gains by d+1 for d blocks. Dually grow U from bottom by taking least maximizers over supersets. Both sequences terminate after at most 2d strict updates and one unchanged pass. Thus L is the greatest eligible lower pin and U the least eligible upper pin. Apply the U meet and then the L join. This gives the safe interval [L,L∪U], even when L is not below U. Every safe interval must leave the coordinates U minus L free. Sol independently proved uniqueness of the free set for inclusion-minimal intervals by composing clamps, including ties.

A cheaper sufficient rule takes l as the largest ideal avoiding all ever-negative coordinates and u as the downward closure of ever-positive coordinates. The same construction gives [l,l∪u]. This can be weaker. With one service where x needs y and gains are +2 for x and −1 for y, both signs survive but pinning both on is optimal.

## Evidence

Historical Git triples and discovery costs in toll213/data.log, 18 synthetic traces from switch226 on private bc7436e771d256d67015a51da45b879bfe2c590201d5925041f8279b4ca0e2fd. The services are negative raw transient target overlay bytes for recursive syntax observations. This covers repetitions and reorderings of those specific services. No compilation guarantee. Remaining block counts follow.

|Triple|All|Singleton trace|Cycle|
|---|---:|---:|---:|
|021|77|0|0|
|604|39|18|18|
|513|36|10|16|
|120|16|0|0|
|144|27|0|3|
|168|18|4|4|
|192|22|0|5|
|216|20|0|0|
|240|26|0|1|

Seven cycles met the ten-block bound. Across all 126 temporal solves, counted residual visits fell from 7846020 to 749692 plus 58522 on 348 discovery cuts. **Signs alone gave exactly the same free sets and 749692 visits** without discovery cuts. These counts exclude mask extraction, arithmetic, graph assembly and replay checks. Prefer signs here. All lifted plans were legal and their costs agreed with full cuts and sign cuts. Testing 2360 possible intervals on 64 tiny orders confirmed the extremal characterization and gave seven cases where signs left more variables.

From Slot set E to this directory and run bash "$E/replay.sh". Replayed with 4295b377c2c6a436a1a4078f596e8fe6c14699333b0daba0ba904d2068910ae4. Next test whether any universal menu, even outside the clamp class, must realize every pattern on the free suborder if switching can be separately charged by file and edge.
