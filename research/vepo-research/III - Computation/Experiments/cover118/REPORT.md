# A single acquisition witnesses two independent obligations

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Model a stable store by a known bipartite graph. Each of n nonempty rows is a revision requiring evidence of its independently unknown private prerequisite. Each adjacent column identifies a required file class of equal path, mode, language, content and recipe. A singleton probe on a disabled row returns only its private error. On an active row it reveals both activity and the class payload, which can itself be a file-level error. All singleton outputs are required. Payloads are independently unknown across classes and can be reused exactly within a class, with revision-specific projection. No hidden storage changes. This differs from [stochastic probe-commit matching](https://www.cs.toronto.edu/~bor/Papers/APPROX-RANDOM2022.pdf) in having a common unknown gate for all edges at each row, controllable order, adversarial gates and mandatory coverage even on failure.

## Certificate and causal bound

Let A be active rows, b their number of distinct neighboring classes, r their maximum matching size. The exact minimum instance certificate has n+b−r probes. Every gate must be witnessed. Distinct classes obtained on the first probes correspond to a matching by choosing their first revealing rows. Every remaining class requires another probe. Conversely use a maximum active matching first, test every remaining row and then fill any outstanding classes. This direction chooses the evidence after knowing the instance.

A causal policy computes one maximum matching of size R ignoring gates, probes its edges first, then probes each remaining row on a still unseen incident class if possible. Complete every missing class on an active witness. Write f=n−|A|. Distinct active first observations form a maximal matching of size m≥r/2, since an unmatched active row had all neighbors taken. Also m≥R−f. Thus the excess δ=r−m is bounded by all three of

    floor(r/2), f, n−R.

The third follows from r≤n−f. In particular 3δ≤r+f≤n. This gives a **4/3** upper bound against the certificate and equality to the optimum when no gate fails or the original graph has a matching saturating every row. No claim of tightness. Planning time includes finding that matching. A simpler maximal-only policy needs no initial optimum but gives the weaker 3/2 guarantee in Sol's review.

## Separation

Take six rows, two for each of xy, xz, yz. For the first probe x on an xy row, make that row and both xz rows active. A perfect active matching exists by using y on the first row. The first probes now reveal at most x and z. Cost at least seven versus six. Relabeling gives a fixed input for each deterministic policy. Repeat on disjoint copies to obtain linear excess. Sol also shows at least 73/72 expected ratio on a fixed input via a distribution of 12 choices. The triangle need not correspond to two fixed path groups. With fixed path groups use two copies of every pair in a two-by-two grid. When x is first probed on xy, activate that row and both xz copies with z the other class of y's group. The same obstruction gives at least nine versus eight.

## Evidence

Python 3.13.12. Run python3.13 -B test.py. Two identical passes, each enumerating 78078 incidence/active examples with one to six unordered rows over three classes. Compare the matching formula to direct minimum covering by nonempty subsets on every active row. Verify all three bounds. First-matching policy met the optimum on 77071 and lost one on 1007. An independent minimax game chooses untested rows and classes before their gate outcomes. Extra probes can wait because class results contain no gate information. Choosing an unseen class within a row weakly improves final coverage over a previously seen one. For all 791 graphs through five rows over three columns there was a causal zero-excess policy. The doubled triangle, doubled two-by-two grid and simple three-by-three grid each have minimax excess one. 85788 cached game states. No Vepo execution here. Next realize the private gates via independently required Git base objects and verify closed report projection at actual saved IDs.
Evidence manifest SHA-256 49db10bc1dd8f26493259252ba944dc4722c1708939270939d31534e58cb147d.
