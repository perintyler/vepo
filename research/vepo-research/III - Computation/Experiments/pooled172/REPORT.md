# The exact two-group cost of synchronization

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same 4096 uniform mask pairs as twins171, six shared symbols, idle permitted, hard gate and class evidence on every input. Minimize positions first and nonempty calls second. This is a specialized application of [Dean and Givan's homogeneous state aggregation](https://cdn.aaai.org/AAAI/1997/AAAI97-017.pdf) with relabeled actions and a separable pruning bound. No minimal quotient claim.

## Recurrence and certificate

Keep pending classes with known-live representatives plus a multiset of fresh edges with covered endpoints erased. Empty edges still need gate evidence. Choose any fresh submultiset and any subset of pending classes on the current path, buying one repeat per selected class. Live fresh reports add their endpoints to pending. Erase bought classes and tested live endpoints of this path from pending and all remaining edges. Canonicalize by permutations of the two x classes and two y classes separately and swap groups as needed. Preserve edge pairing. Physical class and row identities remain in the execution layer.

Each normalized action has identical possible transition counts on every state it represents because untested gates remain uniform independent. Different representatives with the same repeat charge, nonempty flag and successor multiplicities are interchangeable for this objective. End with no pending classes and no untested edges. Sum continuation values with product multiplicities. Immediate charges multiply by 2 to the power of the number of fresh rows. Thus integer totals are exact. A separate worst-excess ceiling would require more state as Sol observed.

For a fixed word the primary minimum separates by group. All jointly optimal actions are drawn from local primary minimizers by backward induction on product actions and transitions. Retain all such options through secondary pooled-call optimization. For adaptive symbols retain the whole product for each next symbol. Bound its repeats below by projecting the proposed actions to independent local continuations. Each projection can simulate the other group's independent residual bits. When the repeat lower bound ties an incumbent, only equality on both projections can improve the secondary objective. Then the larger of the two projected minimum call totals at their respective repeat optima lower bounds the joint call total. Scale each local total by the other group's number of completions. These bounds and nonnegative partial costs justify all search cuts.

## Results over all pairs

| control | positions | nonempty calls |
|---|---:|---:|
| independent with separate six-call limits |54400|38016|
| fixed xyxxyy |54528|17475|
| fixed xyxyxy |54528|17125|
| fixed xyxyyx |54528|17137|
| fixed xyyxxy |54528|17161|
| fixed xyyxyx |54528|17173|
| fixed xyyyxx |54528|17221|
| adaptive shared |54450|21128|

The fixed rows cover all position-optimal words up to path exchange. Independent uses twice the single-group total of 297 calls scaled by 64, without pooling. Adaptive beats the strongest fixed positions by 78 with 4003 additional calls. Comparing these two policies alone the switch price is 78/4003 positions per call. The true optimum at a positive price may be a third policy. Relative to fixed xyxyxy the adaptive compiled choices save one on 126 masks and two on one, lose one on 50 and tie on 3919. The offline matching bound is 54272.

The 50-position difference from independent execution is unavoidable under the common symbols. For the selected optimal tree, the sum of local Bellman action gaps telescopes to that difference. gap.py assigns 38 of it to states with two rounds remaining and 12 to three. Sol's mirror counterexample has one pending x with one fresh x candidate and, in the other group, the y analogue. Two rounds cost two repeats jointly because both symbols are required and neither candidate is guaranteed. Alone each costs half a repeat. The program verifies the example. Restricting every joint step to individually adaptive minimizers is therefore unsound. The positive root gap also rules out an everywhere locally minimizing policy in the actual fixture.

## Verification

Python 3.13.12. Run python3.13 -B on pair.py fixed, pair.py adaptive, replay.py all, gap.py all in an adjacent private copy. Four serial passes. Adaptive exact search visited 3457 joint states and 38577 child combinations. Independent physical reconstruction in replay.py used the same computed choices with explicit row assignments, checked all gate and class obligations and matching bounds on all masks, and reproduced both optimum totals. It exported 204 reachable fixed and 290 adaptive entries in 11186 and 15350 bytes. No native or timing claim. Next compute a priced schedule and test the actual transport tradeoff.
Evidence manifest SHA-256 841a778b84106b578b826abda76bfe4a8f8c99163a45f12a5889c1048d33a2fe.
