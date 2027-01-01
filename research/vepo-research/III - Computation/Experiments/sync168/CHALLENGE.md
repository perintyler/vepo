2026-12-19T19:38:01Z · Independent paper challenge · Model inference cost unknown

# Synchronizing independent groups

The concentration claim holds if the groups are independent copies and the sampling distribution has full support on the finite local types for which correctness is required. A local type specifies query answers and the required result. The proof also works for distinct group laws with a uniform positive lower bound on the atom probabilities and with the fixed-word comparator summed over those laws. Hard correctness on additional zero-probability types can invalidate the conclusion.

## Fixed words and bounded failure costs

Let (s) be the alphabet size, (k) the round cap, (W=s^k), and (C) an upper bound on total acquisition cost per group over (k) rounds. Pad shorter words with idle rounds. Let (p>0) be the least probability of a local type. Choose a terminal failure charge (L>C/p). When a forced word and a local history leave no legal action, allow a move to an absorbing failure state with no further acquisition charges. A noncertifying terminal history also incurs (L). All local continuation values lie between zero and (C+L). These artificial failure moves are only used for the comparison.

For a fixed word (w), let (V_{w,t}(h)) be the single-group minimum expected remaining acquisition cost plus failure charge after (t) rounds at local history (h). The terminal value is either zero or (L). A deterministic policy failing on any type pays expected charge at least (pL>C). A deterministic minimum exists by finite backward induction. Hence (V_{w,0}) equals the exact optimum for every feasible word, and exceeds (C) for every infeasible word. If a feasible word exists, the minimum of these penalized values is precisely the best feasible fixed-word cost.

A deterministic global transcript fixes the shared path choices and all local actions. Every combination of local types consistent with the individual action-and-answer histories reproduces that transcript by induction. Therefore hard correctness for every product input implies that each group's realized terminal history determines its own required result. This accounts for global output rules and arbitrary dependence of local action choices on prior feedback from other groups.

## Concentration against cross-group adaptation

For each word, replay the global policy on the same product input with the shared paths forced to that word. Keep its local action choices whenever the forced transcript is consistent with its original scheduling rule and extend them arbitrarily otherwise. Fix any random seed of the original policy first. For a forced transcript, the conditional distribution of the unrevealed local types is the product of the local posteriors, by the same transcript argument. Expose the outcomes within a simultaneous batch one group at a time, with the batch decisions fixed before exposure. A group's incurred cost plus change of its local value has nonnegative conditional mean by the Bellman inequality. Its centered increment lies in an interval of width at most (C+L) when acquisition cost is determined by the action, as it is for positions. For outcome-dependent costs one can use (2C+L) instead.

Sum over the (Mk) exposures. By telescoping, the forced total acquisition cost plus terminal charges is at least (M V_{w,0}+Z_w), where (Z_w) is the sum of centered increments. Conditional Hoeffding bounds give (mathbb E e^{-lambda Z_w}leq e^{lambda^2 Mk(C+L)^2/8}). This applies to each replay separately. Summing the moment bounds over all (W) words and minimizing over (lambda>0) bounds (mathbb Emax_w(-Z_w)) by ((C+L)sqrt{Mklog W/2}). The words need no independence.

The original policy follows one of the forced replays exactly and incurs no failure charges there. Consequently its expected cost per group is at least
[
min_w V_{w,0}-(C+L)sqrt{klog W/(2M)}.
]
Running the individual optimum on every group using one minimizing feasible word gives the upper bound (min_w V_{w,0}) when there is such a word. The statement therefore has the claimed rate. If there is no feasible word, the lower bound still applies with (min_w V_{w,0}geq pL), so hard-correct global policies cannot exist for all sufficiently large (M). The argument uses an upper bound on every allowed action sequence's acquisition cost, including histories in the forced replays.

## Sharp order and a support counterexample

For a separate finite example, use a two-round cap and paths (G,A,B). Every group has an independent fair gate bit and an independent fair payload bit. Only (G) can acquire the gate, at cost one. Local success requires both bits and a payload action can only follow a gate acquisition. For a gate of zero, acquiring the payload costs one on (A) and two on (B). For a gate of one, swap those costs. A cost-two action can be modeled as a two-position batch requiring both positions to recover the payload. Both fixed feasible words have expected cost (2.5) per group. If (N) gates are zero, choosing the cheaper second path globally gives total cost (2.5M-|N-M/2|). For (S=2N-M), (mathbb E S^2=M) and (mathbb E S^4=3M^2-2M). Hölder's inequality gives (mathbb E|S|geq(mathbb E S^2)^{3/2}/(mathbb E S^4)^{1/2}), and Cauchy–Schwarz gives (mathbb E|S|leqsqrt M). This yields a per-group saving of order (M^{-1/2}).

Now make every sampled gate zero but retain both gate values in the correctness domain. On gate one, remove the (A) payload action while keeping (B) available. The only hard-correct fixed word is (GB), costing three per sampled group. The hard-correct adaptive policy chooses (A) when every observed gate is zero and (B) otherwise. It costs two per sampled group for every (M). This gives constant advantage when the correctness domain extends beyond sampling support.

The full-support theorem proves the proposed rate for finite uniform activity masks with fixed payloads in the correctness domain. If arbitrary payloads are required for correctness but held fixed during sampling, a further justification is needed, for example a model in which payload contents never affect legal actions or whether a local history certifies the acquired data. The sharp-order example above is a separate finite query model. The exponent for the square instance remains open here. No enumeration or tests were run.
