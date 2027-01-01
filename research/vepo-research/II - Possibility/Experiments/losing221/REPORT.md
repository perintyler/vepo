# Exact minimum static selectors via projected losing sets

For the overlay218 menus find a smallest fixed subset of the nonempty rejection masks on distinguishing, positive-price paths that suffices to route any query batch to one optimum. Return the first candidate whose strict loss is impossible given these test answers. Ties may be resolved differently on each observable outcome. Same private bc7436e771d256d67015a51da45b879bfe2c590201d5925041f8279b4ca0e2fd, Git IDs and costs from toll213/data.log. Bounds are for this fixed menu and test vocabulary.

|Triple|All available tests|Necessary and sufficient|Feasible full answers|Routing nodes excluding final default|
|---|---:|---:|---:|---:|
|604|53|31|92312064|23614|
|513|37|23|2025472|9760|
|144|4|2|16|5|
|168|6|3|12|3|
|192|8|4|88|9|
|240|2|1|4|1|

021,120,216 have one candidate, hence no decision. Both large problems closed without a resource refusal, contrary to forecast. At 604 the raw compiler used 77316 nodes, 78847 threshold subproblems and 2366454 sorted insertion shifts. Cumulative simultaneous projection visits 412676 with peak 74132 cached failure states. Subsequent separate selector construction used 69584 nodes, of which only 23614 are reachable before the last default. Costs omit upstream parsing, menu construction and actually returning the overlay. No timing inference.

## Method and proof

A full hit mask is feasible iff each one occurs in some root signature contained in that mask. Necessity is immediate. Taking all contained signatures proves sufficiency and gives batches to replay. Compile this condition to an ordered binary diagram with larger root sets first. Conditional on feasibility a candidate loses iff some pairwise price difference, a signed integer sum of hit bits, is at least one. Extend [pseudo-Boolean interval compilation](https://www.cs.upc.edu/~iabio/papers/bdds-JAIR.pdf) with the feasibility node as a state. Compute extrema over feasible suffixes, return whole or empty outside the active threshold range. Otherwise branch and intersect the intervals where both answers are unchanged after shifting the high threshold by its coefficient. This preserves exactness by induction. Union all strict losses for each candidate.

A static support works iff the intersection of all projected loss relations is empty. Every attainable observed answer must leave at least one candidate optimal on every completion. Unattainable assignments never enter a projection. Sol confirmed the criterion. Traverse one losing witness per candidate in lockstep on selected features and permit different branches elsewhere. Skipped variables can freely match other witnesses. Each tuple agreeing on tested bits requires at least one variable on which the tuple differs to be tested in any valid solution. Solve the accumulated hitting constraints and repeat. First allow one, then two disagreements per tuple to find stronger constraints. Only the final unrestricted search can certify sufficiency. Witness tuples in second.log. The lower bound is replayable by recovering actual batches and comparing their explicit prices.

An independent projection pass existentially ORs branches of unobserved bits and verifies empty intersection directly. Replayed lower witnesses, checked their exact hitting bounds and routed singleton representatives, extremes and 96 seeded batches per triple. 96 tiny instances checked 704 static supports and all 704 input bit patterns against direct feasibility, prices and routing. Ordered diagram and simultaneous product sizes can each be exponential. From Slot set E here and use bash "$E/replay.sh". Passed including evidence 8ad63c67d05fce524d36f3ec149dcf502fb0d84a101c1308acfd8ebaef05bb6f. Next exploit unreachable and tied outcomes to reduce routing storage and measure decision work separately from answer construction.
