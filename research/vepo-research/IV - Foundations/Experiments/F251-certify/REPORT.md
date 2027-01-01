# Certifying connectivity without learning all checks

Fix h≥1 ordered checkpoints and m≥2 other one-time actions. Use F247 prefix rules involving at most two free actions and arbitrary checkpoint statuses. Equivalently, in each gap independently permit any forbidden membership patterns on up to two actions. A passing history verifies every prefix of an entire schedule. Assume deterministic checks based only on that state. We seek r histories such that **if all pass**, every compatible rule system has a connected graph of legal orders under safe adjacent swaps. When two more passing endpoints are supplied, their common guaranteed-safe path can then be found by F250 using all prohibitions still consistent with the data. This positive certificate need not identify all feasible states or certify that any selected history will pass.

## Exact test for a given design

Assume r>0. At checkpoint k write the r-bit column of each free action's membership in the passing histories. At an adjacent gap, say edge x→y is available when no tested prefix in that gap has y present without x. This edge means an unknown rule could require x before y there. Include both endpoints of the gap in the observations.

Reject a design according to these tests, for every checkpoint.

1. Two complementary columns occur.
2. Within each class of identical columns, form two directed graphs of available edges, one for the left gap and one for the right. Reject if their union has a directed cycle, with the following exceptions. At the first checkpoint in an all-zero class reject exactly if there is at least one right edge. At the last checkpoint in an all-one class reject exactly if there is at least one left edge.

If neither test rejects, the design certifies connectivity.

Proof of rejection. In case 1 a compatible rule can place the checkpoint between the actions. Exclude both present at the end of the left gap and both absent at the start of the right gap. Monotonicity makes these valid gap rules. Either orientation is feasible, but swapping a single pair cannot change the orientation. In case 2 take a simple cycle, using each edge only in the gap where available. At the checkpoint, the actions of the cycle must agree in membership. At an internal checkpoint both values are feasible by executing all before the two gaps or all after. At the first checkpoint the left edges form an acyclic graph whenever some observed history puts the entire class before it. Such a history orders those actions inside the initial gap. The dual holds at the last checkpoint. Hence at each outer gap the actions can be executed in a topological order when needed, including when there is just one checkpoint. In the exceptional all-zero case the left graph is complete. Any right edge and its left reverse yield a two-cycle with each side acyclic. The all-one case is dual. This gives two incompatible groups of legal orders.

Conversely, by F247 disconnection requires a variable nontrivial implication class. A sign change inside it uses an implication between actions at one cut, giving complementary columns. A class of one sign contains a horizontal directed cycle, directly or from a reverse nesting edge created by a gap cycle. All its bits have the same observed column. The horizontal edges are available on one adjacent side each (reverse the cycle to read precedence). A cycle using only an initial-gap prohibition graph forces all its actions after the initial checkpoint. A final-gap cycle similarly forces them before the last checkpoint. These classes cannot vary. Thus the test detects every possible obstruction. The qualification over every compatible system matters. Adding prohibitions can destroy an entire component.

## Bounds and two regimes of equality

Let R(m,h) be the minimum number. Then

    R ≤ min(h+1, 1+ceil(log₂ m)),
    (h−1)(m−2^(r−1)) ≤ rm   for any sufficient r.

The first design executes all free actions in a common order in one gap per history, using each gap once. Available edges respect that order and columns never complement. The second is a [separating system](https://ris.cdu.edu.au/ws/portalfiles/portal/27237104/Thesis_CDU_22697788_Phanalasy_O.pdf) with an extra bit. Use distinct columns with a common leading zero. For each row execute all ones before the entire checkpoint chain and all zeros after. No two columns agree or complement. This certifies connectivity even though many local patterns may never be tested.

For the lower bound, in an internal gap consider the actions never executed in that gap by any test. Their constant-within-gap columns must be distinct up to complementation. Equality lets an adversary impose equal membership throughout that gap, feasible with both actions earlier or both later. Complementation permits a checkpoint-between constraint. Hence at most 2^(r−1) actions avoid the gap. Sum over internal gaps. Sol cert251 supplied the distinct-column bound, here strengthened by the complement condition.

Write L=min(h,log₂ m). As L grows this yields R=(1+o(1))L. For example r≤L−2 log₂ L−2 would force r≥(h−1)(1−1/L²), a contradiction for sufficiently large L. When m is fixed and h sufficiently large, equality holds in the binary design since every smaller r eventually violates the lower bound.

For h≥3 and m>(h+1)^h the common-order design is optimal. Otherwise r≤h tests give two actions assigned to exactly the same gaps in every test by pigeonhole. Each internal gap must have at least one occurrence of this pair. Moreover gaps 0 and 1 together need at least two. With at most one, put opposite orders on the two gaps, matching the single observed order if present. This creates a compatible lock at the first cut. Similarly the last two gaps need two. These two windows are disjoint and all remaining internal gaps need one each, requiring h+1 tests. For h=1 or 2 two tests always suffice. For h=2 run all actions in the middle gap in forward and reverse order, leaving no available edges there. One test never suffices since two actions on opposite sides allow betweenness, while an equal-side pair admits opposing orders at the cut.

Earlier bounds.md tried a stronger count based on joint executions in adjacent gaps. This fails since actions executing in different gaps can also expose an asymmetric pair pattern. The alternating-gap proposal also missed untested internal gaps. Both were withdrawn in correct.md before computation.

## Checks

Python 3.13 -B design.py. On m=2 with h=1,2 compared every pair of positive histories with an independent enumeration of all rule systems, including 3 and 59 disconnected systems respectively. The test agreed in every case. At m=3 and h=3,4 no two histories suffice. At m=h=3 the criterion accepted 34104 triples with replacement. Common-order and binary designs passed the tested sizes. Aggregate 397634 systems, comparisons or designs. Inference unknown. Saved 4504f4f78106c2d1a4d98053e04aa7df3c3ca12eabd6b8de003028637c97d77c, base d6036f206787580a4b0f6d8548b43e1579589ecf. EVIDENCE.sha256 digest 4d8af7348d87dc63509149867456c3d66f3b97ad347d22144d07e807b6b6ce3b.

Next ask how independent, randomly ordered investigations compare to the best coordinated positive certificate, and whether random collisions undergo a sharp threshold.

