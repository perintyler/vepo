# Automatic peak and cumulative optimization through a pivot

Private 5259ab43cbabd393fcb8037434956961109f518c4e2f6922202ac5fd3cb3ecd9. Same spelling observer and exact historical pins of transfer139 and history118. All results are retrospective. No target supplied to either solver. CPython 3.13.12. From Slot run bash "$E/replay.sh" with E pointing at pivot142. Stages exercised separately and wrapper syntax checked. First run failed to reset the record cursor when dropping proofs between edges, fixed in pivot2. Evidence cfc86cfa3343330f1d70052b020e4ae2ad29a737cf82385707d5a8592d2e17e6.

Choose the top pivot of adjacent141, search its threshold from a greedy upper capped by its endpoint witnesses, testing the previous two levels before bisection. Compile the ordered diagram product. Remove nonpivot nulls with zero singleton and complementary costs. Submodularity sandwiches each marginal between zero and zero, so moving nulls first is optimal for a nonnegative objective. Visit each surviving predecessor once. Conditional on this edge, unrestricted totals separate into independent orders approaching the edge from both endpoints. Apply engine138's signed [Sidney-style decomposition](https://arxiv.org/abs/1607.07598) to each. Recompute all costs of the best order. Only a witness meeting the pivot limit proves both optima. Further check its entire total with direct closure. This is a sufficient certification method.

|Pair|Initial peak|Proved peak|Total|Insertion peak / total|DD keys all levels|Reduced edges|Block table states|Shared strict DP states|
|---|---:|---:|---:|---|---:|---:|---:|---:|
|126|71|71|428|71 / 443|1210|2|138|2432|
|150|138|138|915|138 / 915|995|256|18260|cap|
|174|11|11|51|11 / 51|20|256|546|2048|
|198|12|12|69|12 / 69|86|384|6608|1920|
|222|32|31|108|32 / 109|159|16|156|512|

The two improvements over repeated insertion from transfer139 match obstruction140. Engine138 default certification was 0/5 here. In older histories the new approach closes 168,192,240 and falls short of the known peaks on 120,144,216. All accepted optima agree with earlier proofs. The recorded 150k state limit applies to the shared subset solver. Engine138's local tables use its own 4M cumulative state cap and reached 335460 in aggregate on 240, with no individual table over 32768. Scores, seed work and projection scans in second.log are separate costs. For instance 150 used 1152611 score terms plus 378762 projection terms and 319761 seed charges. On 198 even table states alone exceed the full subset universe. No time claim.

The strict comparator lifts every null placement and memoizes the subset recurrence on each side, rejecting illegal states. It counts admissible paths and minimum totals with ties, multiplying independent sides and summing across disjoint edges. Counts agree on 126,174,198,222,168,192. The comparator hits the state cap on 150 and 240. On 160 seeded tiny hypergraphs (14200) the exact pivot bound sufficed on 127, the relaxed approach certified 124, all compared against full subset optima. Sol pivot142's path plus weighted clique exhibits peak 8 but relaxed minimum 35 at peak 9, verified peak-constrained minimum 37 in 32 ways. No proof of global optimality follows merely from a tight peak bound and an unrestricted total.

Next build a direct solver combining the complementary core and pivot methods. Recompute lower bounds independently and report unresolved intervals clearly.
