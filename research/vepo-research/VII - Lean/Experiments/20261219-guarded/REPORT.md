# General substitution reduces to polynomially many linear feasibility queries

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Main result

For d visible sources and two possibly different lists of L and R target ranks, the full history decision takes at most

    (L + R) d²

adaptive queries to nonnegative rational linear feasibility. The input is a pair of explicit optional natural-cost tables. Missing entries, repeated operands, comparable inputs, hidden targets and arbitrary costs are allowed. No diagonal, reach transitivity, unit-edge realizability or common target hypothesis. Shared IDs use their common lexical order. The result decides universal substitution over all legal separated extensions for the ordered maximal list and the raw and reduced winner including absence.

Envelope.Guarded.Job.decision is a Boolean decision tree. QueryBudget.decides proves the exact answer provided the query interface is correct. QueryBudget.budget bounds the number of query nodes visited even with an incorrect implementation. The model uses pure functions. The tree is adaptive and need not be materialized. QueryTree scans each remaining letter once per round and the initial alphabet length bounds the rounds. Each query uses ≤d columns, ≤L+R+2 inequalities apart from nonnegativity and integer coefficients of input bit size up to a constant. The remaining computations on explicit tables are polynomial. The latter size and bit-cost statements are mathematical inspection of the construction. Lean proves the oracle reduction and call count. It does not prove the bit complexity of LP or the supplied table functions.

QueryWord.localQuery provides a checked implementation via the earlier scaled Fourier–Motzkin solver. Its correctness is verified and it may grow very large. Polynomial decision follows using a polynomial-time LP implementation. This experiment does not implement or benchmark one. A decision can be cheap in oracle calls even though writing down the shortest distinguishing word explicitly requires exponentially many operands.

## Proof map

QueryWord.RationalPoint represents a vector by nonnegative integer numerators and a shared positive denominator. Missing coordinates in a short list mean zero and unused trailing entries are ignored. The comparison multiplies each natural demand by that denominator. Clearing the denominator preserves all demands because they are nonnegative. Conversely integers are rational points with denominator one. ExpandCounts and QueryWord.queryWord turn a feasible nonnegative vector into a word over the listed alphabet and conversely, up to permutation. Duplicate labels cause no issue.

GuardedRules permits a rule to be waived if some letter satisfying its guard occurs. Fix a current support S. Keep only inequalities whose guards miss S. For each x in S ask if they admit a solution using x at least once. Delete all failed coordinates simultaneously. Every actual solution using only S survives this relaxation. At a nonempty fixed point, concatenate one witness per remaining coordinate. Nonnegative demands make the active constraints closed under concatenation. Every other guard now fires. Thus survivesAll and attainAll show that the returned support contains all feasible supports and itself occurs if nonempty. The test nonempty specifically asks for a nonempty word. The empty alphabet correctly fails it even for an empty rule list.

GuardedLive.rules restricts the alphabet to inputs reaching a proposed winner. Length at least two and the presence of each required prefix label are ordinary demands. For each competitor, either some source cannot reach it or its total cost minus the proposed winner's cost must be ≥1 for an earlier competitor and ≥0 otherwise. link and same prove exact agreement with the earlier disjunctive search. The earlier support lemma handles repeated prefix multiplicities by scaling. live gives liveness after arbitrary visible suffixes.

GuardedHistory compares the two visible reach tables and interleaves ranks in both orientations. In the left search its ranks become 2i+1, the right ranks 2j. A left victory signals strict improvement in the original pair of cost and rank, including when there is no right answer. Reversing covers the other direction. A common absence produces no victory. Duel.pureLaw and Duel.history discharge these steps. runLaw handles the listed rectangles, with off-rectangle entries ignored. For arbitrary relations the intermediate equivalence assumes Valid shortest-distance tables, Listed coverage and a common Bound.

GuardedReuse uses the same oracle reduction for prefix comparison. raw requires valid complete lists, visible prefixes of lengths at least two and a common Bound. fullReuse additionally requires Strict, transitivity of the strict visible relation used by maximal reduction. The Boolean switch permits either NoFork or all legal extensions. The oracle call theorem above concerns history comparison only.

## Prior work and independent challenges

[Jonsson and Bäckström, A Linear-Programming Approach to Temporal Reasoning](https://cdn.aaai.org/AAAI/1996/AAAI96-183.pdf) establish polynomial satisfiability of Horn disjunctive linear relations via LP. Here each guard is a disequality of a sum of nonnegative coordinates to zero, and the remaining clause is one ordinary inequality. This is a special case. The checked support construction, count interpretation, explicit query budget and history and prefix reductions are the results here. No claim of novelty for general Horn feasibility.

A fresh Sol on the preceding binary experiment suggested coordinate feasibility and greatest support via LP, initially enumerating discrepancy certificates. The two-direction tagged construction avoids enumerating outcome pairs. Another Sol checked the argument, identifying the need to justify interleaving, absence and integer scaling. Allowing negative demands can destroy union closure. Among three letters and words of length at least two impose total length ≤2. Two different two-letter supports can be feasible and their union cannot. A separate Sol inspected the types with three read-only commands, confirming the scope of the query, prefix and runtime claims. Inference costs unknown.

## Checks

guarded_control.py compiles the tree from source. It compared 13,122 history pairs with direct two-source scoring and visible reach. The largest observed call count among those pairs was ten against a bound of sixteen. A shifted tie control with costs through five agreed under a balanced shift but diverged after a uniform increase. Guarded dependency chains returned supports [0,1,2,3], [0], [] and [] on successively restricted inputs. The empty history agreed at zero calls. A further 3,240 prefix checks agreed with direct small profiles.

Two disposable Vepo fixtures supply stored-parent comparisons. The native chain allowed an unused ancestor to be dropped, detected a changed cost and rejected lost visible reach. The two-source prefix fixture returned true for no forks and false for full extensions, with the replayed native branch switching from clean to conflicting. Synthetic edits to distances test the mathematical decision. Neither the projection nor the script establishes a Rust refinement theorem.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3249 from 86a0333a98dd01ace6fa8777237c6c43563a8bc571fe7552e6dddbcb275fa44f to 4cf24e99951fe0eabd9e296bb134a89247c700b676c8714469c9e21665ca84da. Sync and all 418 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Configured formatting passed with host lock advisory and no Rust tests selected.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-guarded/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/guarded_control.py
    CHECK_CHANGED_FILES="$(vepo ls 4cf24e99951fe0eabd9e296bb134a89247c700b676c8714469c9e21665ca84da research/lean)" vepo check

Next test the exact arity bound for comparable visible sources. Also seek a sharper lower bound for distance three.
Pinned Lean 4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36), Std. Clean audit checked 1,781 theorems in 346 modules. 108 axiom free, others within propext, Classical.choice and Quot.sound.
