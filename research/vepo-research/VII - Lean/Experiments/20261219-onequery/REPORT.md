# One ordinary linear feasibility query for history substitution

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Checked statements

Envelope.Batch.history decides full substitution from visible reach equality and the negative answer to one ordinary nonnegative rational feasibility query. Query execution can be skipped on a visible mismatch. The two tables can differ in targets, contain unreachable entries and assign arbitrary natural costs. IDs share the lexical order used for ties. Repetitions, empty lists and repeated names are allowed. The theorem assumes Valid shortest costs and reach on the interface, Listed enumeration of sources with coverage of all common targets of eligible words, and Bound for both histories at a common old ID limit. No irreflexivity, transitivity, diagonal, DAG or path-length condition is added. runLaw gives the exact specialization to finite table data with unlisted targets removed, localLaw instantiates the query by the earlier verified elimination solver.

The Round 2 Foundations history observation includes the ordered maximal list and raw and reduced winners on every legal separated extension. Algebra's old score comparisons become signed linear forms with lexical strictness encoded by demand one. Duel's two tag orders detect a strict advantage of either history including missing winners. GuardedLive.rules adds the requirement of two operands and lets the presence of an input missing a competitor excuse the corresponding score comparison. BatchHistory.alternative and both transfer these tests to a single system. Thus comparing only old raw IDs, or ignoring visible reach, would check a different claim.

## Why it works

1. For one system on d columns let K be one plus the sum of absolute coefficients and natural demands of all unguarded fallbacks. The short-witness theorem gives a satisfying word of length at most B = d floor(sqrt((d K²)^d)) whenever the guarded system is feasible. BatchSize.short first interprets every guard as a choice between hitting a set and satisfying the fallback. The auxiliary plan enumeration occurs in the proof only.
2. Add M = K(B+1) to the coefficient of each letter satisfying that row's guard. If a guard fires even once, the unmodified score is at least −KB on a short word, and the demand at most K. With no hit the score is unchanged. Conversely any solution works for the original disjunction. BatchCharge.eliminate proves existence in both directions. An individual arbitrarily long word may fail the charged test.
3. Give each alternative a separate nonnegative selector. Replace each right hand side by its product with that selector. Require the sum of selectors to be at least one. Clearing a common positive denominator keeps every row valid since all demands are nonnegative. Pick any positive integer selector, and the associated block alone satisfies the original inequalities at scale one. A single witness also embeds with selector one and zero elsewhere. BatchBox.oneLaw and askLaw give those steps. BatchUnion.disjoin splits the names into disjoint even and odd parts, padding the other block with zeros. BatchCompile.single handles any list of systems, including the empty disjunction.

## Size, scope and prior work

BatchCompile.dimensions proves an exact count of one extra column per task, with every task row preserved. The final hit rule adds a single inequality. For m total target positions in the two tables and d visible positions this gives at most m(d+1) columns and exactly 1+m(m+1) rows excluding coordinate nonnegativity. Repeated names count as positions. By inspection, the nested tags cost at most m extra bits per name. For input coefficients of magnitude ≤C, K≤1+(m+1)(d+1) max(2,C) in each task. M therefore has O((d+1) log(2+d+K)) bits. These are encoding estimates. No bit-cost or runtime proof for the solver or for arbitrary table functions. The old adaptive comparison may be preferable for small dense subproblems. This theorem concerns decision, with no witness-size guarantee on commands or solver responses.

Compare [Jonsson and Bäckström on Horn DLRs](https://cdn.aaai.org/AAAI/1996/AAAI96-183.pdf), [Balas on disjunctive programming](https://www.sciencedirect.com/science/article/pii/S0166218X9800136X) and [Vielma on big-M formulations](https://juan-pablo-vielma.github.io/publications/Mixed-Integer-Linear-Programming-Formulation-Techniques.pdf). The selector construction uses the classical scaled block idea for nonemptiness only. Here the finite guard payment comes from a replacement theorem and needs no binary variables. No claim about convex hulls, optimization objectives, or priority.

## Review and controls

Sol independently derived the payment and selector reduction and suggested an undersized payment test. The proof uses a lower bound one on total selector mass where the reviewer proposed normalization to exactly one. With x≥1, y≥2x, and the last row excused by x present or requiring −2y≥1, M=2 and M=4 both fail. M=5 succeeds. Dropping the marker admits zero on an impossible block. Empty disjunction, one empty feasible block, impossible blocks, mixed alternatives and exact dimensions were checked. A second Sol read ten sources in two commands and confirmed hypotheses, list semantics, query shape and the distinction between decision and extraction. Inference cost unknown.

batch_control.py checks all 81 ternary two-by-two tables against 16 cyclic partners each in two source placements. Independent direct signatures use visible reach and five samples covering singleton, tie and biased mixed counts. All 2,592 comparisons matched, including 193 equivalent pairs. A disposable native chain uses stored parents and lexical rank to compare deleting a dominated base, changing a distance and dropping a visible ancestor. The answers were true, false, false. Perturbations are table interventions. No claim that Vepo rewrote a stored edge, or that these tests prove Rust correctness. The first private draft lacked the fixture import path, corrected before the saved run.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3264 from 91a496dbab3d2b072ff62a7ac3f11ae019e350e9aae03a7d6f0e2d05d1bc7503 to 06f19ce0e5dee9dd871dd51342ff58b0d443c81f47c03af9102977fc233b24be. Sync and all 462 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 384 modules, 2,004 theorems. Dependencies overlap, propext 1,882, Classical.choice 1,703, Quot.sound 1,781, 120 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-onequery/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/batch_control.py
    CHECK_CHANGED_FILES="$(vepo ls 06f19ce0e5dee9dd871dd51342ff58b0d443c81f47c03af9102977fc233b24be research/lean)" vepo check

Next use a checked integral alternative theorem to certify both answers independently of query search.
