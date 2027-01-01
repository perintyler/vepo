# Deciding which targets can ever win

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Result

Given a table of shortest costs or missing entries for visible sources, the verified Lean procedure findSuffix either produces a visible suffix that makes a specified target win on the original prefix or returns none exactly when no such suffix exists. This works for empty and singleton prefixes too. No guessed repetition bound or external linear solver is needed. The executable tests agree and full decide the preceding two prefix equivalences for raw and complete graph observations. The Boolean fork selects arbitrary extensions when true, no branching when false.

## Natural constraints

Counts.Rule has signed coefficients indexed by coordinate names and a natural demand. The dot product with a list of natural weights must reach the demand. Equal names can occur repeatedly and carry separate weights. Missing weights act as zero and extra entries have no effect. CountSolver.sound checks both correctness and exact output length. complete and reject cover the converse. CountCases.search handles a conjunction of finite disjunctions by searching plans containing one selected rule per clause.

Eliminate a coordinate by retaining all nonpositive rows restricted to the tail, which expresses their compatibility with a nonnegative first coordinate. Also combine every positive row with every strictly negative one using the opposite coefficient magnitudes to cancel. CountProject.lower checks forward preservation. The reverse statement is existential. A particular solution of the projection may have no integral lift with that tail unchanged.

CountScale.factor multiplies all positive first coefficients. Given a projected witness, rescale the tail by this product D. For each positive first coefficient a, propose D/a times the positive part of that row's deficit on the original tail. Take the maximum including zero. All positive rows are satisfied even with their demands multiplied by D. The projected pair constraints ensure every proposal fits every upper bound on the first variable. CountRestore.raise then relaxes scaled demands to original ones using nonnegativity. General signed right sides would invalidate this argument.

CountExamples.scaling shows why restoration cannot simply round. For 2x ≥ 1 and y ≥ 2x the projected y=1 works, yet no integral x extends it. Adding y ≤ 1 makes the unrestricted signed-demand version unsound, as signedFailure illustrates. The solver returned projected [2] and original [1,4] where the first draft expected [1] and [1,2]. Both smaller assignments are feasible in their respective systems. No minimization is promised. The examples use kernel reduction.

[Tobias Nipkow, Linear Quantifier Elimination](https://www.proof.cit.tum.de/~nipkow/pubs/jar10.pdf) verifies elimination in Isabelle and explains the lower and upper pair construction. [Lean mathlib's linarith documentation](https://leanprover-community.github.io/mathlib4_docs/Mathlib/Tactic/Linarith/Frontend.html) describes a Fourier–Motzkin oracle for contradictions. Here feasibility, natural witnesses and rejection are verified directly in Std for the nonnegative-demand fragment. The main application is the reduction of hidden ranked winners, not a claim of a new general elimination method.

## From counts to request equivalence

Envelope.Winners.Table returns an optional natural cost. Valid requires exact reachability and correct shortest distances at every visible source for every ID. Listed requires an exact enumeration of visible sources and a list covering all common targets of every visible word of length at least two. Extra targets and duplicates are allowed. These are representation hypotheses. Missing entries on infeasible comparisons have no numerical significance.

1. Restrict the allowable inputs to those reaching the desired target i. Require total count at least two and at least one occurrence of each prefix input. ExpandCounts.encode proves that all words over these choices are represented up to permutation.
2. For every listed rival j require either positive weight on an input missing j, or a total cost for j at least that for i, raised by one if j has earlier rank. WinnerRules.missLaw and beatLaw check these alternatives. WinnerProblem.problemLaw gives the exact semantics. The dated amendment replaced enumeration of input supports with these disjunctions.
3. FindWinner.wordLaw uses support invariance to establish liveness. The solver word need only contain the prefix's distinct names. WinnerSuffix.pad builds a true suffix for the original multiplicities by appending copies of the word with a reserved occurrence erased in each. witness verifies the returned suffix, impossible verifies every rejection. The input prefix must be visible for the equivalence.
4. DecideEdges restricts the alphabet to sources reaching a competing ID, thereby computing the edges from the last result. DecideGaps uses only numerical comparisons between relevant live IDs. DecideRaw.agreement and decideRaw prove the two exact decisions. DecideFull.decideFull also compares the ordered maximal list by stable filtering. Both extension equivalences assume visible prefixes of length at least two and Bound. Full needs Strict for visible reach. Extension paths use Envelope.Path, so reaching an old target via a visible entry requires an old row path from that entry.

The procedure is finite for finite lists. Materializing plans, projected systems, large products and expanded words can be expensive. can avoids expanding the witness word. This is a correctness reference without practical size or speed claims.

## Review and checks

Fresh Sol independently identified the scaling argument, signed counterexample and slack for strict comparisons. A second Sol checked the final types in three read-only commands. Luna checked ties only at the initial triple and did not establish impossibility for arbitrary counts. The direct check instead uses a target that is always strictly worse than another in the presence of the third input. Inference costs unknown.

elimination_control.py builds the dependencies in a fresh directory and executes Lean over all 81 two-input two-target partial tables with entries absent, zero or one. On four prefixes, comparisons of liveness and both raw equivalences matched all 3,240 independent decisions using competition_control.profile. For prefixes of length up to three in this family, four repetitions of a favorable input suffice to overcome any deficit. A single exclusion handles infeasibility. Finite agreement does not prove the universal result.

The positive three-input test has costs (4,5,7,5), (6,4,5,5), (5,6,4,5) with the last ID requested. Winning requires 0 < a < b < c < 2a for positive counts of all three. The smallest triple (3,4,5) works. The constructive solver returned (61,72,120). Setting the first row's third entry to 5 prevents success, even after changing its first entry to 7. The test also creates the previous disposable fork, reads actual parent edges and full IDs, and supplies the resulting lexical two-node table to Lean. With two versus four copies of x, full returned true for no forks and false for arbitrary extensions. A computed suffix forced the parent on the longer prefix. This checks correspondence on a fixture, without certifying graph extraction, Rust arithmetic or conflict behavior.

## Reproduction

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. Clean CLI and MCP 2bb27f6. Guarded op 3230 from 1597cb1f35dd38454fca77bc889cccec169debdde87683cafb2163fcbcb5fcc0 to d53c452446c4b88a8c2504da0cb099db3a40086d4f1b8a98b2fdb50e3d711a52. Sync and 361 paths, full IDs, modes and bytes verified. No recurring Vepo failure in usage review. Configured cargo fmt passed with host lock advisory. No Rust tests selected.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-elimination/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/elimination_control.py
    CHECK_CHANGED_FILES="$(vepo ls d53c452446c4b88a8c2504da0cb099db3a40086d4f1b8a98b2fdb50e3d711a52 research/lean)" vepo check

Next derive a decision procedure for substitution of two different histories on arbitrary finite interfaces, with a distinguishing query on failure.

Pinned Lean 4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36), Std. Clean audit checked 1,534 theorems in 297 modules. 102 axiom free, others within propext, Classical.choice and Quot.sound.
