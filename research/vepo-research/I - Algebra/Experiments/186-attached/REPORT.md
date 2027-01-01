# Keeping atomic jobs while validating their inputs independently

Restore PROGRESS.md with one additional independent precheck of each initial file state. Attach it as a prerequisite to the file's introducing job. Require that job to actually change every file it introduces. Later reverts are allowed. Jobs touching one file form a chain. The precheck must not also gate unrelated work. A report respects union, and its bypass mask must never lose evidence under progress. Specify a set S to bypass at the all-checked cut before jobs.

**Theorem.** The minimum alphabet is the number of ideals in the induced order on

* individual checks in S, and
* introducing jobs with at least one introduced file outside S.

Project full progress onto these elements. Bypass the checked members of S and all files already introduced. For a dropped job all its files are in S. For a retained job its completed checks in S are already included. Thus the mask is determined by the projection. It merges by union.

For necessity every projected ideal lifts to its downward closure. If two differ at a retained job, a newly changed file outside S is bypassed in the lift containing that job, even after a revert by monotonicity. The other lift lacks its check since that check leads only through this job. If the projections differ at a retained check, join both lifts with all checks except that one, without jobs. One result dominates the all-checked cut and must bypass that file. The other lacks its check. Either way the labels differ. As in PERSISTENT, the threshold against the largest ideal missing each check gives a dominating projection by taking S to be the checks individually detectable. No job lacking the introduction in its past can independently certify that test.

## Every mixed difference of the label count is nonnegative

Let F be the possible masks of introduced files over job ideals. F contains the empty set and is union-closed. Allowing individual checks S gives exactly the family of unions of a member of F with a subset of S. The projection above and its masks determine one another, since each retained job has an outside-S witness. Hence their counts agree.

For every candidate mask X let I(X) be the union of members of F contained in X. This lies in F. Then X is obtainable exactly when X minus I(X) lies in S as a subset. Consequently the optimal count is

    Z(S) = Σ over D ⊆ S of m(D),
    m(D) = number of X with X minus I(X) equal to D.

This gives a nonnegative Boolean Möbius transform, related to the mass representation of [Grabisch](https://arxiv.org/abs/0811.3373). No normalization is assumed. The argument for the union family applies even beyond job ideals. In particular each individual marginal price at the empty set remains a lower bound in every context. A free check at the empty set is free everywhere, since its singleton is already in F.

## Implementation and evidence

attached.History constructs the extended downsets without breaking transactions. codec calls the rank and unrank engine of PROGRESS. choose maximizes nonnegative gains for individually remembered checks. Within a job all its prechecks have the same order neighborhood, so only prefixes by descending gain are needed. Prune by singleton lower prices before counting the next projection. Counting and search may be exponential. Exceeded caps raise OverflowError.

Run python3.13 -B -m unittest test_attached. Enumerated 60,874 expanded ideals across 1,550 choices of orders, file assignments and selected sets through four jobs and four files. Tested direct masks, prices, inversion of the complete price function against residual frequencies and 450 selection optima.

At d6036f206787580a4b0f6d8548b43e1579589ecf retain all 249 first-parent transactions with same-file dependencies, including 92 introducing jobs with 432 files. The independent checks are synthetic. The original 6,832 tags require 13 bits. Only 11 introducing jobs allow even one of their checks to be remembered within the 8,192-label limit. The optimum for either preflight count or workload savings took 387 search evaluations after singleton screening. One solution uses 8,176 labels to bypass six checks at preflight (introducing job indices 0, 3, 4, 4, 5, 13). Over the 250 chronological interruptions it removes just 35 of 74,692 repeated guards. Verified all stop counts, six chronological compositions and twenty pairs of arbitrary ideals with merges and both recoveries for each objective. These counts are conditional on independent validation, monotone evidence and the given DAG. No speedup of the original history is inferred.

Sat Dec 19 22:37:34 UTC 2026 parent 44203d3a763539f55556bc11aeb99d8979fc73940a4b349cab2efa1cd8f05c00 new 28ffd714f52954f1009f306542947add3d80a7cde459f4b01a21893ad0746bb1 op 3423. Clean CLI MCP 2bb27f6. Verified 481 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 499 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol attached_review independently confirmed projection via minimal lifts. Next compute the retention frontier directly using forced historical prefixes.

Evidence manifest SHA-256 357a01db39d10b491543f6164881fd8c216e55563ab820742dffb5a77490fdff.
