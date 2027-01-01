# Full history substitution as a finite winner search

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Result and API

Envelope.Duel.Data.run takes a finite list of visible IDs, two finite target lists and two functions from source and target to optional natural cost. It returns none exactly for substitutable histories. A rejection supplies a legal distinguishing extension and query via a short description. It handles arbitrary finite alphabets, partial rows, lexical ties, repetitions and absence without a search horizon. The procedure concerns all future graph observations, not payloads, successful acquisition or arbitrary CLI outcomes.

Data.runLaw and runCertified require no hypotheses for the mathematical histories determined by these arguments. Data.row explicitly restricts sources and targets, so omitting a visible ID from the targets also removes reachability to that ID. For external histories use diagnoseLaw and certified with a common upper ID cut, exact source list, target coverage and correct distance tables. Valid requires exact reach and correct shortest costs from every visible source. Listed covers every common target of every visible word of length at least two. The two sides can use different target lists. No old diagonal, metric, shortest-path uniqueness, target visibility or transitivity is assumed in this model.

## Proof and witnesses

The release's full observable comprises the ordered maximal inputs, raw winner ID and winner ID after maximal reduction. Inputs are compared with multiplicity and absence. The earlier Envelope.equivalence recovers exact pure optima (both ID and numerical total) from all extended raw IDs. The following results complete the finite decision.

* DuelReach.history proves Substitutable iff Pure and visible ReachEq. Agreement passes along every route to a visible input and preserves stable filtering. Conversely add one fresh child B of x and compare [B,y]. Its maximal list is [B] iff x reaches y, otherwise [B,y], including x=y. DiagonalReach.needed keeps every extended raw winner unchanged by toggling a dominated diagonal yet fails full substitution. With UnitRows, the earlier theorem recovers reach from Pure itself.
* Interleave each left target i as 2i+1 and each right target j as 2j. A smaller old ID still wins a score tie. The right side wins a tie in both cost and old ID. DuelRows.strict proves a winning odd copy is an optimal left target strictly beating every right alternative. If no odd copy can win, every left sum has a weakly better right competitor. DuelLaw.directional proves both directions by attainment. pureLaw tests both orientations and covers empty feasible sets. This is an auxiliary cost table, with no requirement of a graph realization.
* DuelTable.usable and paired verify the synthetic representation. DuelSearch.first runs the preceding verified natural solver for possible odd winners at empty prefix. Pure is decided by two failed searches. The combined numerical optimum and winner matter. In a single direction even an identical score with an earlier right ID correctly suppresses an odd winner.
* DiagnoseHistory.diagnose first checks ordered visible pairs for reachability differences, then both directions of strict improvement. A reach witness uses one unary vertex. For an odd winner, DuelProbe.exhibit sends its old word and winning total to the Round 2 threshold construction. Every queried input is fresh and each fresh vertex has at most two parents. On the improving side the given old winner survives. The other side cannot return that ID at or below the same threshold. Each witness uses B from the common cut, computed as one plus the maximum listed ID with a zero fallback by HistoryData.

## What happens at an old endpoint

A fresh Sol challenge identified a material semantic fork. Envelope.Path requires a fresh-to-old route to terminate through an old row entry, even at the first visible endpoint. StopAtEntry.Literal also allows a path starting fresh to stop at that endpoint immediately. exactEndpoint proves the two relations agree at all lengths over every legal separated extension iff every visible x has H x x 0. This is a statement about path relations. It does not assert that every failure of this condition changes observed IDs.

StrictEndpoint mechanizes the critic's example. Visible 1 and 2 both point to 0. There are edges 2→3→1 and optionally 2→1. Take positive-length old paths only. Both histories have identical visible reach and 0 wins all visible words at unit cost per input. Endpoint.equal proves full equivalence under Path. Give 4 parent 1. Under Literal, query [2,4] selects 1 with the shortcut at cost two and 0 without it on a cost-three tie. Thus generalizing the theorem to literal stopping on arbitrary nonreflexive rows is false. Ordinary reflexive shortest paths include the zero diagonal. A separate Sol reviewed the final statement scope and both directions, including the representation caveat, with three read commands. Inference costs unknown.

[Erik Paul, Theorems 1–2](https://www.informatik.uni-leipzig.de/~epaul/MaxPlusTree_full.pdf) studies equivalence via two dominance directions for finitely ambiguous weighted automata, using occurrence vectors. Here each alternative has a single additive column with partial reach. The tagged reduction preserves ranked labels and absence and produces legal distinguishing graph probes. No priority claim.

## Deterministic checks

history_control.py executed the Lean diagnostic on all 6,561 ordered pairs of two-by-two tables with entries missing, zero or one, twice. Targets were either the visible labels or both hidden. The independent oracle compares reach and exact outcomes on the two pure repeated words plus count ratios 1, 2 and 1/2. For these costs the only possible interior switch is ratio one. On either open side the winner is fixed. The sampled total 2u+v or u+2v uniquely determines the two binary coefficients of its winning column. The equal-count sample checks the tie itself. All 13,122 decisions agreed. Visible targets yielded 109 equivalent pairs, 5,936 reach differences and 516 score or ID diagnostics. Hidden targets gave 269 equivalent pairs and 6,292 diagnostics. Every returned counterexample in those batches was reconstructed and replayed on the two tables.

The older sliding-tie histories (3,3) versus (2,4) also passed. Changing the second to (4,4) produced a correct but impractically long certificate, 65,536 copies of each source and total 393,216. The test verifies the multiplicities and independently replays the separating two-operand probe. It avoids instantiating the full oversized chain. The first draft hit a name ambiguity in the executable control. The final test uses an unambiguous name and prints only counts for the large case.

A disposable Vepo repository supplies the initial chain. The script verifies its stored parent edges and assigns ranks from full IDs. With the child and grandchild visible, removing the hidden root is safe. Changing the grandchild-to-child cost from one to two yields a raw discrepancy, while dropping the child as a target yields a reach discrepancy. These alterations are synthetic controls on the extracted table. They are not writes to the implementation or a claim that arbitrary counterexample graphs are native compositions.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. Clean CLI and MCP 2bb27f6. Guarded op 3233 from d53c452446c4b88a8c2504da0cb099db3a40086d4f1b8a98b2fdb50e3d711a52 to f7548b10388be0377f6d5bdf2ee1dde19e62dce23d13ad3993584b57bc3f79db. Sync and 373 paths, full IDs, bytes and modes verified. Usage review found no recurring Vepo failure. Configured formatting passed with host lock advisory. No Rust tests selected.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-historytest/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/history_control.py
    CHECK_CHANGED_FILES="$(vepo ls f7548b10388be0377f6d5bdf2ee1dde19e62dce23d13ad3993584b57bc3f79db research/lean)" vepo check

Next reduce the diagnostic word before constructing a graph and seek bounds on its length independent of the number of candidate columns.

Pinned Lean 4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36), Std. Clean audit checked 1,579 theorems in 308 modules. 103 axiom free, others within propext, Classical.choice and Quot.sound.
