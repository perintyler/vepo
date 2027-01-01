# All reachable ordered byte traces with one bottleneck pass per observation

Choose one word occurrence from each explicit menu and concatenate to length n. Keep duplicate indices. A deterministic oracle chooses a binary predicate on one final byte from its earlier answers and emits the ordered predicates, answers and an arbitrary stable leaf label. Repeats, holes, empty words and singleton retained gaps are allowed. Reference released choice23 9c40f99c0bd4bd31382e8218e1ef8c3ec1d4a9fce45ec2f0304d853c66ef5704 on d6036f206787580a4b0f6d8548b43e1579589ecf, Vepo 2bb27f6. No native assumptions or edits.

Exactly k calls suffice for k reachable traces. Changing an unobserved independently assignable label shows worst-case necessity. The challenge is to find just those branches feasible under a changing common prefix of observed answers.

## Bottleneck lemma

Use a layered DAG. Vertices (i,a) mean i choices consumed and a bytes emitted. Arcs append one indexed word. Endpoints are (0,0) and (m,n) for m menus. Trim by prefix and suffix length extrema, leaving holes to path feasibility. Find an initial path or certify emptiness.

For a reference observation of length q, tabulate each position and byte's earliest disagreement, sentinel q for none. Reverse overwrites take O(n+q) on a fixed alphabet. Give every arc the minimum over its emitted bytes, with q for empty words. The minimum along a complete path is its first difference. The predicates may be adaptive because the first differing test is reached after identical earlier answers.

Compute best bottleneck from the source and to the sink by forward and backward maximum-of-minima DP with attaining pointers. Use −1 for unreachable and q for an empty path. A score r<q occurs iff some arc of weight r has prefix and suffix optima on its two sides at least r. Necessity uses the arc attaining the minimum. Sufficiency concatenates both recorded optimal paths and this arc. This single calculation finds all reachable siblings. Verified round 14 Algebra's coordinate marginals suffice to test every position individually. Combining attainable bytes without paths can lose feasibility, as with menus (empty,1) and (empty,0) targeting total length one.

Maintain pending disjoint trace prefixes with one witness each. Initially the prefix is empty. For a prefix length l query its witness and emit the full observation. For each feasible divergence r≥l create the prefix of r unchanged answers followed by the opposite answer at r (zero based), with the recovered witness. Every remaining vector has exactly one such first difference. This disjoint refinement induction proves the call count. The induction and bottleneck lemma are Lean candidates.

Let M include menus, words and all literal bytes. At maximum surviving layer width W≤n+1, generating and scoring arcs costs O(WM). Including seeding, total scheduling time is O((k+1)(n+WM)+sum q) plus oracle and label costs. Keep one arc per attainable score plus DP pointers. Reconstructing a witness takes O(m) and materialization O(m+n), paid only k times for a nonempty family. Share prefix references. Python copies prefixes for checking and counts the overhead. Fixed lengths give W=1. For just one universal assertion on interval menus, released choice23 is already linear.

## Conditional quadratic barrier for a prescribed sibling

Assume for every fixed ε>0 some c rules out O(h^(2−ε)) Orthogonal Vectors on two h-element lists in Boolean dimension d=ceil(c log h). Prescribed first divergence then has no truly subquadratic algorithm in total explicit size. This holds with at most two alternatives per menu, binary alphabet, nonempty words of lengths at most 11, interval length sets, an attainable reference and equality tests reading strictly increasing coordinates. This is a lower bound for one specified sibling. It does not multiply by k.

Number both lists A,B from zero. Put L=18+4d, P=hL, n=3P+(2h+3)L. At each end put P menus (0,00). Start the middle with an L-byte sync block 1111 followed by zeros. For each A row give these menus in order.

* Entry is ten zeros or eleven bytes with only offset 5 set to one.
* Each bit a_j contributes the fixed four bytes a_j000.
* Exit is 10000000 or 000010000.

Append h+2 flag blocks, each L bytes with only the first bit one. Split fixed sync and flag blocks into singletons. In the reachable reference use all short entries and exits, short left pads and long right pads.

Put F=P+(2h+1)L. Before F test for zero everywhere except the following permitted one positions. For absolute block number u and zero-based residues allow

* residues 0,1,2,3 and 5,
* 10+4j and 12+4j, plus 11+4j iff B_(u mod h)[j] is zero,
* L−8, L−6 and L−3.

After these tests read F. The initial four consecutive ones fit only at phase zero modulo L. Hence left padding has length P+tL with 0≤t≤h. Each row begins at phase zero or two. The long entry works only from zero, since residue seven is forbidden. Data at phases zero and two always passes. At phase one it passes exactly when the two rows are orthogonal. The short exit works at phases zero and two and the long exit only at one. Activation thus permanently advances the phase to two. All distinguishing row markers are tested where necessary before F, even the latest possible exit one at most F−3. The strip covers F for every feasible shift. Only activation flips the reference one there to zero. For a pair (i,j) choose t congruent to j−i−1 modulo h in 0 through h−1. Activate just row i and use P−tL−2 long right pads. Conversely the unique activation in any witness identifies an orthogonal pair. The construction takes O(h(d+1)) words so logarithmic factors cannot absorb a fixed exponent improvement.

Sol separately derived an arity-three construction with parity padding and a repeated coordinate. [Backurs and Indyk](https://arxiv.org/pdf/1511.07070) give OV reductions for regular-expression matching. [Gabory et al.](https://drops.dagstuhl.de/storage/00lipics/lipics-vol259-cpm2023/LIPIcs.CPM.2023.11/LIPIcs.CPM.2023.11.pdf) study elastic-degenerate string intersection. The restriction here concerns one prescribed answer after successful earlier tests. No native lower bound or priority claim.

## Checks

Python 3.13.12 seed 301219. Run python3.13 -B order.py | diff - first.txt. For 480 tiny adaptive systems including 176 empty, 6,902 vectors, 1,014 balanced and 445 distinct observations, every dispatch, prefix and reachable sibling agreed with exhaustive enumeration and repeated constrained DP. Including seeding, DAG work was 9,273 placement attempts and 8,795 score bytes versus 6,353 attempts and 6,409 checked bytes for separate feasibility without witnesses. Early exits matter.

Six controls include 256 calls on eight fully observed bits, one for 128 duplicate positions, 65 for a 64-bit first-one query and 13 for a displaced one among 24 optional zeros. A singleton trace on 128 menus (0,00) targeting 192 bytes used 16,640 arcs and 24,960 score bytes, a loss against a homogeneous check. A length hole led to zero calls. Among 120 OV cases the 94 positives and 26 negatives matched both solvers and direct dot products. The batched solver examined 3,043,684 score bytes and the single branch control tested 1,080,224. No timing or unobserved inference estimate. Native work must handle conservative masks, budget exhaustion and source unavailability.

Evidence manifest SHA-256 4828a10aae451c005f26d8d9d501a3320ed12830e191a02eba464050eec17892.
