# Independent challenge

The quadratic candidate enumeration can be replaced by a degree-sensitive exact join. A uniform near-linear dependence on ambiguity would also give a corresponding algorithm for an unrestricted batched bipartite edge-reporting problem. The reduction below establishes that obstacle within the mask model, conditional on allowing an arbitrary alphabet and explicit finite masks. It supplies no general lower bound on deterministic preprocessing.

## Replacing pair enumeration

At level (b), represent each distinct aligned target tuple by an edge from its left half-tuple ID to its right half-tuple ID, using separate vertex copies. Intern these IDs by exact sorting and use sorted adjacency lists for deterministic edge lookup. For source start (i), let (A_i,B_i) be the reported half-tuple IDs at starts (i,i+b/2), respectively. The parent IDs at (i) are exactly the edges induced by (A_i	imes B_i). Exact membership follows by checking the two halves and joining their IDs. Each edge identifies one distinct concrete tuple.

Write (d_b) for the number of edges at level (b). Orient them from earlier to later in a minimum-degree deletion order. Every subgraph of minimum degree (r>0) has at least (r+1) vertices and at least (r(r+1)/2) edges, so every outdegree is (O(sqrt{d_b})). A priority queue suffices to construct the orientation deterministically in (O(d_blog(d_b+1))) time. Mark the two input lists in separate vertex arrays, then scan outgoing adjacency of all marked vertices and emit exactly those edges whose opposite endpoint is marked. This emits each matching edge once. One can choose per start between scanning and the Cartesian product by summing outgoing degrees over marked vertices before scanning.

With (K_b) denoting the measured level ambiguity, a start costs, up to logarithms,
[
  Oigl(1+|A_i|+|B_i|+
     min{|A_i||B_i|,; (|A_i|+|B_i|)sqrt{d_b}}igr).
]
Thus a coarse total is soft-(O(n(1+Kmin{K,sqrt n}))) after the base level, using soft-(O(n(1+K))) memory. The sharper per-level bound uses (d_ble n/b). This helps large (K), shallow edge graphs or uneven lists. The graph alone can have (K^2) edges at a level, so this improvement does not imply a universal subquadratic exponent in (K).

Charge mask representation and exact base-level membership separately. In particular, a proof of the advertised full preprocessing bound needs a way to build singleton acceptance lists within that budget or to account for construction failure. For finite explicit mask lists, one can sort membership records by symbol, aggregate distinct mask IDs, and retain lists only for source symbols. The input membership records may themselves exceed the ambiguity-based budget. Take the cost of reading or querying the actual representation into account. A budgeted implementation must discard incomplete index results and run the direct exact checker on exhaustion, retaining the same diagnostics. Include (Q) and the total direct comparison positions in its fallback cost.

## Unrestricted join reduction

Given a bipartite graph (E) with nonisolated vertices (L,R), take (s) supplied pairs of lists ((A_j,B_j)), and ask for the edges between the two lists for each pair. Set (e=|E|). Use distinct symbols (x_j) and (y_j) for each query, a private tag (t_v) for each vertex, and disjoint guard symbols. Define each left mask (M_u={t_u}cup{x_j:uin A_j}) and each right mask (M_v={t_v}cup{y_j:vin B_j}). The private tags keep concrete masks distinct even when memberships coincide. For each edge ((u,v)), put (M_u,M_v) in the first two positions of an aligned four-position target block and put a singleton target guard mask in both remaining positions. If a concrete target string is required, use the private tags and the target guard there. Set the source to (x_1y_1cdots x_sy_s), padding the two strings to a common length (n=O(e+s)) with their respective guards. The target guard symbol never appears in the source.

Only clean edge blocks can match at length two. Left and right alphabet separation excludes cross-query substrings that begin with a right symbol. Lengths four and larger have a target guard in every block and therefore no matches. Length one records list membership. Thus for these instances (K) is the largest of the individual list sizes and the per-query induced edge counts. The shared explicit mask descriptions occupy (O(e+s+sum_j(|A_j|+|B_j|))) records in total, allowing dictionary references at target positions. Preparing that representation has the same linear record cost up to sorting. If the trace representation requires copying memberships at every edge appearance, charge that expansion separately.

This embeds arbitrary lists and arbitrary edges even when all queries have empty answers. A claimed uniform soft-(O(n(1+K))) construction for these representations would process this join at the bound above, within near-linear candidate volume when lists are uniform and answers are small. It must exploit more than the output bound. For example, for one local query with two (K)-element lists and only pair-membership probes to an unknown relation, certifying an empty answer takes (K^2) probes in the worst case. Global access to the edge dictionary invalidates that oracle lower bound, so it cannot settle the preprocessing claim. The reduction also does not settle fixed binary alphabets or a parser-specific mask vocabulary. The open proof obligation is a uniform faster batched join or a lower bound under a specified computational model and trace representation.

## State bound

A sufficient exact condition is that for every state (q) and generating symbol (a), every (xin M(q,a)) satisfies both
[
   M(q,x)=M(q,a),qquad delta(q,x)=delta(q,a).
]
Fix a source substring and an initial state of an accepting target block. At each position the source symbol is in the target-emitted mask, so the equalities imply that feeding the source symbol from the same state both reproduces the target mask and reaches the same next state. Inductively, the entire concrete mask tuple is determined by that initial state and the source substring. There are at most (k) such starting states. The argument counts distinct tuples, independent of how many aligned blocks emit each tuple.

If “transition effect” means only successor state, the claim fails with one state, self-loops, (M(q,a)={a,b}), and (M(q,b)={b}). Both symbols belong to their own masks, both successors agree, and a source (b) accepts two distinct singleton tuples if the target contains both generating symbols. The sufficient stability property concerns both the emitted mask and successor.

## Costs and evidence

Paper analysis only. Zero test inputs, candidate block pair lookups, direct comparison positions, builds, and network requests. No external evidence was consulted. Model inference counts are unknown.
