# Every pass/fail allocation can approve a bad substitution

Saved 99e7a9fe9475a2849873654cc97027738536dbef04611c16ce4a6827c1348bc7, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 253e186935e9cc46a6787864484fb28dfbab239b05b9a884dc9dd86c2713eb8a. Three shared software regimes. A deterministic first allocation succeeds in some subset of regimes, giving a binary reward vector. Compare all menus of such actions and all priors. This includes every coverage choice of the F379 interior type. A replacement can improve or preserve the optimal value in **all** these comparisons and still lose 9/175 on a graded execution reward. Both diagnostic channels are strictly positive.

## Construction

Set T to rows (7,2,1),(1,6,3),(4,1,5) divided by ten. A has entries (1−T_ij)/2. B reports the T signal with probability q and a recognizable erasure otherwise. Use q=4/7. This changes the [Bertschinger and Rauh Example 18](https://arxiv.org/pdf/1401.3146) pair by a common noisy input map and a new erasure rate. The prior work compares menus with **two actions**. Here we allow arbitrarily many actions but only two reward levels. The original example itself fails the pair-selection test at uniform prior.

Remove dominated and duplicate binary actions. An antichain on three labels has at most three sets. Empty or full stands alone, a singleton mixed with a pair can only have its complement, and the two pure sizes each admit three. Thus there are 8 singletons of the menu space, 9 incomparable pairs and 2 triples. Write a,b,c for optimal expected reward under A,T and silence. The B value is qb+(1−q)c. Both a and c lie between the silence and T values by postprocessing.

For each menu partition the prior triangle by every action tie on each T column **and the silence column**. On each cell the B value is affine and the A value convex. Their difference A minus B is bounded above by its maximum on vertices. All vertices arise from intersections of pairs of boundaries, including prior-coordinate zeros. The corrected exact enumeration finds max (a−c)/(b−c)=4/7 for b>c, attained at uniform prior with all two-element sets as actions. Thus all binary menus accept the substitution. The first enumeration omitted silent ties, giving 1/2 contradicted by that very prior. See AMENDMENT.md. The first result is invalid.

For fractional payoffs take prior (1/3,4/15,2/5) and state rows of rewards (0,2/5,1), (1,0,3/4), (2/3,1,0). F391 returns and independently verifies the gap 9/175 and a matching simulator bound. Sol binary392 supplied a separate separation argument from crease geometry in review.md. This comparison concerns the direction of substitution. Mutual equality in every binary task would imply agreement on arbitrary two-action comparisons by reweighting priors, a stronger condition than one-sided dominance here.

## Checks

From the Slot use PYTHONPATH="$PWD/research/foundations" python3.13 -B -P on the absolute path to corrected.py, matching second.txt. B versus itself and A versus T return zero loss. 36156 units with replay and 26316 reserved for the superseded attempt. Inference unknown. Next ask whether any finite library of graded deployment tasks can suffice when priors can vary.
