# Conditional lower bounds for alternate histories

Fix the ANCESTRAL partial tree observation and the OPSPAN overlap-chain work and span. Keep one witness per nondominated pair. The job graph is topologically numbered from virtual origin −1 to n−1, with one job per arc, fixed integer duration ≥ 0 and fixed file set. Ask for exact union T. Ignore arcs touching outside T, then discard unreachable suffixes. Store uncovered files except those guaranteed on every remaining route. This exception persists after each transition since the current guarantee is contained in the current arc union the next guarantee. The union of *possible* suffix files rules out further infeasible states.

## Compare two particular prefixes

Use the FLOORS representation. At a vertex a label holds work W, current height H and a sparse profile A indexed by future jobs, each entry the largest prior finish on that job's files, modulo floor clipping and optional slack deletion. To test if s can replace t, require W_s ≤ W_t and uncovered obligations of s contained in those of t. A pointwise no-later test suffices but misses interactions.

From t alone, propagate one lower bound per suffix file, initially zero, and one on height, initially H_t. For each future edge e take the maximum F_t(e) of its stored A_t(e), global floor and lower bounds on its files, with empty maximum zero. Add its duration, overwrite touched files with that finish and raise height by maximum. At joins independently minimize each coordinate, including height. This yields a terminal lower bound G_t. Monotonicity in every coordinate proves these bounds by induction on any fixed suffix. Keeping the separate height is necessary even for empty jobs. The pass relaxes remaining coverage constraints.

It suffices that H_s ≤ G_t and for every stored A_s(e) either

* A_s(e) ≤ F_t(e), or
* A_s(e)+K(e) ≤ G_t, with K the maximum weight of any reachable overlap chain starting at e including e itself.

Indeed, unroll the [max-plus recurrence](https://repository.tudelft.nl/record/uuid%3A1add64d4-0dfc-4b5d-9db0-2d4be33dfeb3) on a common suffix without further trimming. Besides common floor and suffix terms, s contributes H_s and terms from A_s(e) followed by chains starting at e. Every such term is matched by t on that very chain or bounded by t's final height. Erased terms preserve the final maximum by OPSPAN and FLOORS. This proves suffix simulation even when some individual starts are understated. The sufficient comparison need not itself be transitive since the implied semantic inequality is transitive.

## Remove whole sets of completions

Compute the cheapest remaining work D by reverse shortest paths ignoring uncovered files. A supplied route must reach the sink with exact support. Recompute its W and H directly. Discard a prefix t if one feasible pair is coordinatewise at most (W_t+D, G_t) and strictly better somewhere. The corner may be unattainable and the two bounds may use different suffixes. Every realization still loses. Strictness preserves witnesses for tied optimal values even when supplied routes are never emitted separately.

## Evidence

Run python3.13 -B -m unittest test_conditional. On 18,992 queries and 58,010 brute paths as in OPSPAN, all variants matched, including supplying one cheapest feasible route where available. The default unseeded pass took 67,446 transitions across queries. On d6036f206787580a4b0f6d8548b43e1579589ecf both unseeded variants still capped at the million comparison allowance. After adding both DEPTHROUTE witnesses as incumbents both variants closed the search. Each used 2,464 transitions, 56,052 charged comparison slots, peak row size 66, 37,765 retained and 202,498 erased profile entries counted repeatedly before dominance, plus 635,630 lookahead edge visits. This accounting excludes graph setup and seed discovery. No isolated benefit from optional slack deletion here.

| Index operations | Weighted span |
| ---: | ---: |
|5758|4792|
|5764|4790|
|5766|4785|
|5768|4782|
|5776|4775|
|5790|4762|
|5798|4755|
|5816|4752|
|5822|4751|
|5830|4744|
|5848|4741|

All eleven witnesses replayed with the same partial guard plan, final files and predicted operation counts. Versus first parent's 6,318 operations and span 5,036 the extrema save 560 operations or 295 units of span. Neither savings includes search or verification cost. These are logical operations and unlimited-processor overlap spans. Native parallel speedup is unmeasured. Full fusion at 3,635 operations uses a different action space. Path identity, audit trails, intermediate observers and planner effects remain outside the guarantee.

Next seek an independent certificate using work-indexed lower bounds at joins. An exact search can cost more than the replay it replaces.

Sun Dec 20 02:15:36 UTC 2026 parent 51ba9c3051c18886cb0eacb49a304ff57c88cf8d5e6305e57b5df56915bf6684 new 013479ebffb5d4173b697a2dcf3441a54e99dfbc5a62d4f14d15c0f5bda6cdae op 3527. Clean CLI MCP 2bb27f6. Verified 667 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 691 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol conditional_review verified the conditional job and height lower bounds. The slack case requires chain unrolling. Next test independent work-indexed certificates.

Evidence manifest SHA-256 a4000fc17a1be3ace2b44a41f7be3d6c63cb3ec9d10c8a4ef54585246d96f9cf.
