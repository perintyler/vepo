# Two hypothetical witnesses suffice for accelerating paid probes

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same hidden scanner model, assumptions, costs and recovery as witness220. Improve the leading expected competitive ratio bound to **4N/15 + O(√N)**. The lower bound remains N/4+O(1). In the spirit of [robust use of predictions](https://arxiv.org/pdf/2407.17712), unverified implications can accelerate purchases even when they cannot authorize service.

## Algorithmic difference

Use c=1/√5 and g=3/5. Keep a row pending when skipped, and recheck the entire pending set for the accelerated rule after every new witness. Every reached row has either been paid or has a direct assignment at the A/B fork from actual paid evidence. Use its hypothetical disclosure set to count it for the two-witness acceleration rule, even if skipped. Two distinct external rows must predict fork evidence. Require the same direct actual support as witness220 to justify a skip. Hypotheticals may only add purchases or trigger early recovery on contradiction. Ignore pilot information until own priority except for the known templates, as before.

Under two actual templates the assignments are correct. Every case with at most one external witness therefore still has coefficient at most 1/4+c²/12. Two or more still allow the same upper cutoffs as witness220, since the basic forced prefix is preserved. The multiple-witness bounds there are strictly below 4/15. With three owners, two actual templates or a non-C-owned A/B fork, the same previous estimates still apply, including the non-C excess term (g−c)g³/12. The extra work of the high-impact sweep, finishing trials and residual exceptions remains O(√N). Computational costs of searching hypotheses are outside this query theorem.

## Hidden C owning the first fork

Consider a nonoptimal actual A/B target of priority x. Let d be the unique optimal C representative and e the other needed owner for the known-three restart, choosing a fixed different owner if d suffices alone. Condition on d,e below x, using priorities as names. Count the fixed true A/B rows below x excluding the target that can disclose d's hypothetical fork assignment from actual evidence. A contradictory disclosure ends the tentative phase, so it suffices to reason while no contradiction has occurred. This witness set uses true underlying types, not observed adaptive events.

If the search is still tentative just before x, every reached true A/B witness has an accurate normalized template prediction by the direct assignment invariant. It therefore counts for acceleration. A skipped C may disclose a false hypothetical witness and cause an earlier purchase. No C can be a source for a direct assignment before the first C has been actually probed. Sol requested explicit rechecking after late arrival and distinguishing early recovery from paying the particular owner.

Conditional on witness identities and the event d,e<x, witness priorities divided by x and d/x are independent uniform variables, including when e is one witness. The target itself has yet to arrive. The following probabilities lower bound stopping tentative work by x.

* No witnesses. The scan must probe d before x.
* One witness w. Either d≤cx or d precedes w. These events have union probability c+∫ from c to 1 of (1−u) du = (1+c²)/2.
* At least two. Every d<gx must be paid by x even if some witnesses arrive later than d. Probability at least g.

Both nontrivial probabilities are 3/5. Early recovery before actual C reaches it by d, and the three-template restart assigns the target by max(d,e) even when a different C row triggered restart. Therefore the target avoids ordinary payment with probability at least (3/5)x². Integrate over x and divide by three for 4/15, equal to the single-witness m=2 charge.

## A ledger obstruction

For a single witness e and d before the target x, an abstract additional payment rule on the ordered region e<d<x gains exactly the same volume as the payment it adds for m=2 on owner < target < other owner. If that volume is V, the two ratio coefficients charged are 1/4+V/2 and 5/18−V/3. They balance at V=1/30. This is only an accounting barrier for rules with this symmetry. It need not be a realizable hard scanner family.

Python 3.13.12 test.py all, 2157080 finite checks and grid cases including extra spurious witnesses and late rechecks, plus rational comparisons. At grid size 1024 the one-witness probability is .600293. No timings. Next test the symmetry against information supplied by the sizes of the disclosed sets.
Evidence manifest SHA-256 8c6de8af84c885d25efe218ad74327efe220e6603e1747cfa3fe3f44809d4375.
