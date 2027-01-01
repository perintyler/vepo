# Bounding the size of a distinguishing request

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Result

Envelope.Brief.run takes the same source list, two target lists and two optional cost tables as the preceding Duel.Data.run. For d input coordinates, K at least two bounding all listed costs, and a returned counterexample of arity m,

    1 + m ≤ (2K)^(2^d − 1)
    probe threshold ≤ K m.

This bound is independent of the number of candidate columns. It applies to the actual output of the new verified algorithm, including repeated names in the lists. It is a coarse bound. It places no analogous limit on intermediate systems, numeric ID lengths, memory usage or evaluation cost. The implementation does not promise minimum arity.

The equivalence and counterexample theorems runLaw and runCertified concern rows induced by the listed entries, with the same Path and reach conventions as the previous report. runBudget handles the explicit finite restriction. ShortHistory.shortLaw and certified also handle abstract histories with exact tables, complete source lists, coverage of common targets for all visible requests of arity at least two and a common upper ID cut. The correctness statements are independent of any price bound. HistoryBudget.budget uses bounds on the table for every target at each visible source. Restriction in BriefData reduces these to listed entries for runBudget.

## Verified argument

For the more general natural feasibility problem, d is the coordinate-list length, and K ≥ 1 bounds each natural demand and each relevant absolute coefficient. CountProject eliminates the first variable by cancelling opposite signs in pairs and retaining nonpositive rows on the tail. After solving that projection the earlier algorithm multiplied all positive first coefficients. Even a repeated copy of the same inequality could inflate the assignment.

TightScale uses the previous product D only in the proof. If the old restored head is zero, try zero at scale one. Otherwise the head y is attained at some lower row with positive coefficient a and deficit t. Then a y = D t. All simultaneous homogeneous bounds on (D,y) still hold on (a,t) by multiplication and cancellation. Thus just one positive coefficient suffices to scale the entire tail. Natural demands again justify relaxing the scaled inequalities. ScaleTrials tests a zero head, the individual unit-scale floor proposals, and the positive-coefficient proposals. It checks all rows before accepting. A floor alone can fail as shown by the half-integral example in CountExamples. ShortSolve proves soundness and completeness. ShortCases lifts the guarantee to finite conjunctions of disjunctions by plan selection.

ScaleBound.projectedSize bounds the next demands and absolute coefficients by 2K². If the projected assignment has sum S, the selected scale is at most K and its head at most K(1+S). Thus one plus its total is at most 2K(1+S). ShortBound.recur solves this recurrence with initial value one at dimension zero, and compact bounds every returned solution. ShortWord.problemSize and bound transfer to the rank-sensitive winner search. The two-history construction doubles the number of target labels, while keeping the same source list. HistoryBudget counts the actual fresh request operands and bounds the charge by the sum over those sources. The reach case always uses arity two and threshold zero.

## Prior work and review

[Von zur Gathen and Sieveking, 1978](https://ii.uni.wroc.pl/~aje/WordEq2015/papers/VonZurGathen.pdf) give determinant-based bounds on the existence of small solutions for integer systems. A fresh Sol independently suggested the stronger existence argument specific to nonnegative demands. At a vertex in the nonnegative orthant, multiply a rational solution by the absolute value of the nonsingular tight determinant. Cramer's rule bounds each coordinate by d! K^d. This argument is mathematical context only. The checked result bounds this program's output with the weaker elementary recurrence. A determinant bound for extracted witnesses remains open.

Another fresh Sol reviewed the exported types and verified the distinction between arity and computation cost. Its initial declaration scan used all top-level Lean modules in this program's Proofs directory instead of the requested subset. All 318 files were checked against this program's saved sources. The reviewer reported three read-only commands and no other directory. Inference costs unknown.

## Executed controls

short_control.py runs the exhaustive and native controls from history_control.py with the new solver. All 13,122 finite pair decisions agreed with the independent outcome checks. Every rejection in this batch was replayed on the reconstructed extension, including the bound checks on score probes. A disposable Vepo chain again gave equivalence after dropping the hidden root, a raw witness on changing one distance, and a reach discrepancy on removing a visible target. Only the original chain is extracted from Vepo. The comparison rows are test perturbations.

The sliding-tie falsifier now has one occurrence of each input and cost six, reduced from 65,536 each and cost 393,216. This is minimal by the arity restriction. With twelve identical copies of the lower constraint 2x ≥ 1 and the upper constraint y ≥ 2x the old solver returned [2048,16777216]. The replacement returned [1,2] with either twelve lower rows or one. These are deterministic output counts.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. Clean CLI and MCP 2bb27f6. Guarded op 3238 from f7548b10388be0377f6d5bdf2ee1dde19e62dce23d13ad3993584b57bc3f79db to 42350a376fec2a4ba4e8bf62006f0f9736302f2d332c1da4346de5487acd2b70. Sync and 384 paths, full ID, modes and bytes verified. No recurring Vepo failure in usage review. Configured formatting passed with host lock advisory. No Rust tests selected.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-smallcounts/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/short_control.py
    CHECK_CHANGED_FILES="$(vepo ls 42350a376fec2a4ba4e8bf62006f0f9736302f2d332c1da4346de5487acd2b70 research/lean)" vepo check

Next test whether an exponentially long distinguishing request is unavoidable even with a small constant distance bound and arbitrarily many fresh vertices.

Pinned Lean 4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36), Std. Clean audit checked 1,621 theorems in 318 modules. 104 axiom free, others within propext, Classical.choice and Quot.sound.
