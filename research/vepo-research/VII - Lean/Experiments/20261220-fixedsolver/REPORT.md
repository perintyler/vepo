# 247. An exact staged fixed-pin optimizer

20 December 2026 UTC. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. 

Possibility asks how to derive local factors without enumerating masks in long files. Map LF records injectively to CutModel.Records.Word letters. A Residual.Site reads one free Boolean index and chooses one of two words. Identical choices model fixed text. Concatenate selected words in file order and allow a decision index to recur. The target and file boundaries are fixed. Energy is unit insertion/deletion distance, source length plus target length less twice the longest common subsequence score, certified by Alignment.costLaw. All assignments of the free indices are allowed after equating copies.

After the first cut attempt, a solver may specialize decisions and try again. PairwiseCost.Ready is the base class. A leaf needs a sum of integer tables of two original variables and a switched cut. M227–231 prove the executable criterion. The input is one such modeled file with arbitrary shared choices. For an engineer-facing account see ADAPTIVE.md.

Compare [Backdoors to Tractable Valued CSP, §3](https://arxiv.org/pdf/1612.05733#page=6) for strong backdoors and bounded branching, and [Kolmogorov and Zabih, §§4–6](https://www.robots.ox.ac.uk/~cvrg/trinity2005/kolmogorov_zabih_pami04.pdf#page=6) for the graph-cut criterion. The base class here tests the complete cost after pinning. Interactions across different sites may cancel. A single file may use an arbitrary number of choices. The goal is to isolate obstructions and compute a minimum sufficient pin list directly from its ordered sites. TRIPLES.md gives the interface.

All finite solver tests here use modeled data. M242 separately verified Vepo LF readback for one example. No native solver, timing, complexity classification or priority claim. Costs unknown.

## Machine checked

After a triple cover, passes is monotone under additional deletions. Repair.grow extends a failure greedily while preserving failure. Its complement in the allowed labels, core, must meet every success. necessaryLabel proves inclusion minimality when the initial deletions are allowed. Each member is the sole hit of some successful extension. This statement has no remaining budget bound and the core can be empty. A seven-cycle requires all seven alternatives.

Repair.seek branches on this core subject to budget. good and enough give the two directions. budgetLaw combines them with M245 and M246. solveLaw returns a minimum allowed fixed list of distinct pins together with a global optimizer. solveIff establishes exact failure when even all allowed coordinates do not suffice. total uses the site labels themselves.

The direct five-label trial still used recursive alignment in price construction. Two long draft executions were stopped and preserved in direct.py and direct.log. TripleRapid uses the certified row evaluation, computes tables directly on residuals and skips a redundant test after proven success. rapidLaw proves equality of the full Option result including list order and assignment function. No speedup bound. A fresh Sol challenge and statement audit checked the search guarantees. A follow-up audit confirmed this equality.

Independent search found 148 successful minimum sets with global minimizers out of 168 allowed-list tests. The five-bit file gave size three and cost twelve. Overlapping triangles require a shared label at budget one. The seven-cycle core has seven members. Draft output parsing needed parentheses around the optional list. The worked example in TRIPLES.md returned ten triples and (3,12).

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3618 from 3f92a9629debf29288e85634755b8a079be4020675b4a39c931e2f95ecff53ce to fb831398ad91027b8f1e27474bab8dbdfa55a32a60600b7fb26686917d0f630b. Sync and all 1596 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,332 modules and 5,390 named theorems. Overlapping counts include propext 5,140, Classical.choice 4,655, Quot.sound 4,884. 245 axiom-free. Both batches of five controls passed fresh shared dependency builds of 162 and 175 modules. LABELS.md returned 8, 20, 2 and the 32-entry table. TRIPLES.md returned 10 and some (3,12).

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-fixedsolver/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/triple_solve_control.py
    CHECK_CHANGED_FILES="$(vepo ls fb831398ad91027b8f1e27474bab8dbdfa55a32a60600b7fb26686917d0f630b research/lean)" vepo check

    python3.13 -B research/lean/label_controls.py
    python3.13 -B research/lean/triple_controls.py

Next test the limits of pairwise branching on negative monomials.
