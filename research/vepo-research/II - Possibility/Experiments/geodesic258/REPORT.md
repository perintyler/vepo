# One bridge gives a global minimum-write route at capacity five

Private 73f234bdf9d61ac24e499df73b5316f19b879db230c1df6f64981526923d7740. Same lexical maps as maps245, full pins donors243/shape.log verified by regenerating tables. A step may change at most five paths to historical versions. The objective charges every path write, including temporary and repeated writes.

All 66 historical donor pairs solved. In 48 cases the Hamming lower bound sufficed. The numbers requiring one through five extra writes were 2, 1, 3, 10 and 2. Donors 5 to 10, where rewrite257 exceeded its insertion limit, need 48 writes for 45 differing paths. Donors 8 to 11 require 16 paths at once without repeats but just one extra write permits five. The extremal synthetic pair of maximum249 reduces an 18-file transaction to five with 22 writes on 20 changed paths. There are ten optimal ordered crossings for that pair. Eleven prior completed cross-component costs agreed. Every route passed direct lexical checks at every step. These are optima at capacity five, which can exceed the minimum feasible capacity within a component.

## Exact metric reduction

Suppose two regions partition a family and within either region any endpoint pair can change directly one write per differing path in batches of size at most k. Suppose also that k coordinates have disjoint projected domains across the split. Every crossing changes those coordinates together and no others. For any per-path directed metric let D be the sum across paths. Then the least route cost from x on the first side to y on the second equals

    min over legal crossings u→v of D(x,u) + D(u,v) + D(v,y).

Every route has a forward crossing, and the directed triangle inequality applies to the prefix and suffix even with additional crossings. Conversely the two internal direct schedules attain both terms. The minimum over an empty set is infinite. Sol's four-step example in REVIEW.md shows why internal distance matters.

This is [separator distance minimization](https://www.runi.ac.il/media/ydkekxrw/dynamicvertexlabeleddistanceoracle.pdf) on a symbolic edge family. Unlike explicit separator scans, the additive objective is a min-plus pass on bridge247's paired diagram. The partition proof is in reach246. Transition SCCs from once248 certify the internal bound automatically. The 312690883191393484800 ordered crossings fit in 274 states with 1301 edges, 9054 pair checks and 31822 internal transition arcs. 28 queries charged 36428 circuit edges plus 5992 local costs. New discovery scanned 10016646 bytes. No runtime inference. All 30 tiny models passed eligibility and 6700 unit or asymmetric distance queries matched explicit Dijkstra.

From Slot set E here and run bash "$E/replay.sh" passing history118 and midpoint174 caches. Stages executed separately, wrapper syntax checked. Evidence 092dbad3d5b656c6013efb7bdfe7cb9ed9a6397615cc46737c040713ee8dafdb. Next maximize this minimum excess over *all* feasible pairs.
