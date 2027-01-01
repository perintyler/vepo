# Cumulative ordering by support events

For a nonempty digit permutation charge at every nonempty prefix the weights of old masks already touched minus the weights of new masks already complete. Inputs are nonempty masks with positive weights and arbitrary overlap. This includes signed residual objectives beyond ordinary cut weights. With m side-specific support terms, solve in O(4^m) gap transitions and O(3^m) interval states, plus input handling, set and integer arithmetic. A gap bitset may cost O(n) bits. Relative to [submodular linear ordering](https://drops.dagstuhl.de/storage/00lipics/lipics-vol374-icalp2026/html/LIPIcs.ICALP.2026.4/LIPIcs.ICALP.2026.4.html) and [vertex-cover parameterization of arrangement](https://arxiv.org/abs/1511.00310), the parameter is the number of support events with no restriction on their cardinalities. No priority claim.

Open each old mask before any member appears. Close each new mask after all its members appear. Opening must precede closing for intersecting masks, and these are all the feasibility constraints on an event order. A digit's eligible gaps are a nonempty interval between its last required opening and its first required closing, including outer gaps where allowed. At each gap charge the net weight opened minus closed for each digit emitted there. Subtract the sum of all new weights once. Opening early or closing late can only overcharge. In a true optimum activate immediately before first contact and close immediately after last contact. The correction restores the reward at its final digit, giving equality.

Use states S,T of comparable event ideals with conceptual outside sentinels so that both real endpoints remain eligible gaps. For an intermediate ideal K charge the net weight at K times the number of digits eligible at K but neither S nor T. Optimize recursively between S,K and K,T. A unit step between ideals or a sentinel and its adjacent endpoint costs zero. Each complete recursion gives an event order and places each digit once by interval contiguity. Every fixed event order admits a recursion choosing the cheapest interior gap first at each step. Each digit then gets its least possible eligible cost. Additional choices remain feasible and cannot beat optimum. A triple of nested event ideals gives each event one of four regions, which proves the transition bound. Sol events152 independently derived the endpoint and correction requirements. Its free digit example is included.

All 87 tiny instances matched both permutations and subset DP. With 12 broadly intersecting terms, synthetic 40,151,1000-digit instances each visited 5554 intervals and 636786 split loop iterations. This excludes mask bit costs. Whole lifted real graphs have 21–125 terms before simplification, exceeding this study's 14-term guard. Use the representation as a lower bound inside triggers147 instead.

Select old supports above one quarter of peak and new supports above one tenth. Move that cost to the event problem on each predecessor domain. The remaining signed submodular total and the reversed suffix still yield independent ordered-block bounds. For 021 the full transfer hit a width guard, then a recorded amendment moved only half the new weight.

|Pair|Old bound|New bound|Certified total|Boundary jobs before / after|
|---|---:|---:|---:|---:|
|402|20167|20167|20169|1 / 1|
|513|14535|15216|15216|2 / 0|
|604|29780|31604|31610|32 / 1|
|615|22861|24511|24517|26 / 1|
|021|93511|94726|95797|18 / 16|

On 604 this used 4736 event split iterations across 64 boundaries, additional to local table work. Results are retrospective on the lexical grouping of integrity144. The lower bound does not handle peak directly. Next ask whether an exact peak constraint can also be imposed through support events alone.

Private f69e747d4b71175e4f781082aefdd6ee54b651e73c3f05229e784a266b0d6baf, same frozen controls as triggers147. CPython 3.13.12. From Slot bash "$E/replay.sh" for events152. Stages exercised separately, wrapper syntax checked. Evidence 6f18bfc1f750f46659cb28bf26e5c576a89929c60809da2da12dd858e51d76bd.
