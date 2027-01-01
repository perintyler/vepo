# Independent challenge to the additive header constant

Recorded 2026-12-19T20:04:20Z. Cost paper only, inference unknown.

The proposed expansion holds in the packing175 model, including adaptive joint feedback. For some constants (C,c>0), the optimum satisfies (Mv+H-Ce^{-cM}le operatorname{OPT}_Mle Mv+H). This argument does not compute (H).

Let (V(s)) be the unframed optimal remaining row cost from local evidence state (s), with (V=0) on completed states. The action at a given symbol is any allowed subset of local rows, including the idle action. Define its Bellman gap as its expected row cost plus expected successor value minus (V(s)). Every gap is nonnegative. In particular, an allowed concurrent request can be executed serially in the unframed problem, committing to its subset before reading any replies. Singleton-row actions are already included, so allowing concurrency leaves the unframed value unchanged. Let (delta) be the minimum strictly positive gap over this finite state and action space, or take (delta=1) if no such gap exists.

At every frame, condition on the entire previous joint transcript and on the controller's random seed. The transcript restricts each group's underlying mask through its own observations. Adaptive choices contribute no further restrictions because the actions are already determined by that transcript and seed. Thus the posteriors factor across groups, and, after the frame's joint action has been chosen, the local successor states are conditionally independent with their ordinary local transition laws. Summing Bellman gaps therefore gives the exact expected row excess over (Mv). Formally, telescope the conditional expectations to the stopping frame. For a finite-cost correct policy the stopping frame is almost surely finite because every header has positive cost. One can telescope first at bounded truncations, use bounded local values for the terminal residual and monotone convergence for the accumulated nonnegative costs and gaps.

For a fixed word (w=a_1cdots a_L), define (F_L) as the set of completed states. Working backwards, let (F_{j-1}) contain the states from which some zero-gap action of symbol (a_j), allowing an idle, sends every positive-probability successor into (F_j). This is exactly the feasibility test for row-optimal execution on the word. Sufficiency follows by choosing the backward witnesses. Necessity follows because any policy achieving the unframed value must take only zero-gap actions along every positive-probability history and finish on every such history. In packing175 there is an optimal serial tree of bounded depth, since fresh gates are exhausted and then each missing class is bought once. The tree's finite set of request words has a finite common supersequence, so (H) exists. Running a witness for a word of weight (H) on every copy, coalescing each frame and omitting empty frames, gives the upper bound.

Fix a word (w) of weight below (H). Initialize all (M) copies in a count (N_0), since their initial states lie outside (F_0). At each step count all copies that have taken a positive-gap action so far, together with the unmarked copies whose states are outside the current (F_j). A copy counted at step (j-1) either stays counted deterministically by being marked, or takes a zero-gap action with at least one positive-probability successor outside (F_j). Let (p>0) be the smallest positive local transition probability, including idles. Conditional on the past and the current choices, survival in the count for previously counted copies is independent and has probabilities at least (p). Newly counted copies only increase the count. Hence for (0<z<1),
[
mathbb E[z^{N_j}mid	ext{past and choices}]le (1-p+pz)^{N_{j-1}},qquad
mathbb E[z^{N_L}]le (1-p^L(1-z))^M .
]

Apply this bound to a simulation that forces (w). It follows the actual controller as long as the next frame symbol agrees, using the same masks and seed. On a mismatch or early stop it idles for the remaining positions. This simulation agrees with the controller on transcripts that complete with exact frame word (w). The calculation does not condition on that future event. At the end of such a transcript all states are in (F_L), so (N_L) counts only marked copies and the actual sum of Bellman gaps (D) is at least (delta N_L). Taking (z=e^{-1}) gives
[
Pr(	ext{exact word }w, D<H)
le e^{H/delta} exp[-Mp^L(1-e^{-1})].
]
The same bound includes the empty word with (L=0).

If (B) denotes realized header cost, then (B+D<H) requires a word of weight below (H) and (D<H). There are finitely many cheap words because the common alphabet is finite and all symbol costs are positive. Their union has probability exponentially small in (M), uniformly over correct joint policies. The deficit ((H-B-D)_+) is at most (H), so the expected total cost, which equals (Mv+mathbb E[B+D]), has the claimed lower bound. For (H=0), nonnegativity gives equality directly.

The argument needs a finite feasible witness word. Finite local states alone do not supply one for a model with fresh randomness on repeated requests. A two-state process with completion probability (1/2) at each positive-cost attempt has finite serial optimum and no finite word guaranteeing completion. The fixed finite evidence acquisition model used here has the bounded tree needed for the claim.
