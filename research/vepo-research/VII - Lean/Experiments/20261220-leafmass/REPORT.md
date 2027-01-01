# 254. Counting reachable leaves by route lengths

20 December 2026 UTC. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. 

Possibility asks how to derive local factors without enumerating masks in long files. Map LF records injectively to CutModel.Records.Word letters. A Residual.Site reads one free Boolean index and chooses one of two words. Identical choices model fixed text. Concatenate selected words in file order and allow a decision index to recur. The target and file boundaries are fixed. Energy is unit insertion/deletion distance, source length plus target length less twice the longest common subsequence score, certified by Alignment.costLaw. All assignments of the free indices are allowed after equating copies.

After the first cut attempt, a solver may specialize decisions and try again. PairwiseCost.Ready is the base class. A leaf needs a sum of integer tables of two original variables and a switched cut. M227–231 prove the executable criterion. The input is one such modeled file with arbitrary shared choices. For an engineer-facing account see ADAPTIVE.md.

Compare [Backdoors to Tractable Valued CSP, §3](https://arxiv.org/pdf/1612.05733#page=6) for strong backdoors and bounded branching, and [Kolmogorov and Zabih, §§4–6](https://www.robots.ox.ac.uk/~cvrg/trinity2005/kolmogorov_zabih_pami04.pdf#page=6) for the graph-cut criterion. The base class here tests the complete cost after pinning. Interactions across different sites may cancel. A single file may use an arbitrary number of choices. Compare [Samer and Szeider on backdoor trees](https://ac.tuwien.ac.at/files/pub/SamerSzeider08b.pdf) for counting leaves in SAT. Here we ask which combinations of three separate optima occur for the same alignment cost, including its physical decision-label bound. The construction concerns semantic residuals after substitution. See LEAVES.md.

The tests below exercise modeled finite tables and decision trees. M242 separately checked LF storage on a disposable Vepo fixture. No claim about a native solver, practical file size or priority. Fresh Sol challenge and independent Sol type review cover M253–257. Costs unknown.

## Machine checked

LeafMass.countLaw proves an integer identity. Sum two to the number of distinct queried labels over all assignments to an ambient list containing the tree's queries. This equals the number of enumerated assignments times the reachable leaf count. The statement requires neither validity nor freshness. As the auditor noted, a list with duplicates counts assignment multiplicities. The stronger count admits initial pins with a duplicate-free pin list inside the ambient list. It only counts consistent worlds and includes the pins in the exponent.

LeafRank uses the pin volume theorem for a single subcube. LeafTax splits that sum on each new query and follows only the consistent child on repeats. LeafMass.compare converts pointwise distinct-query domination to leaf domination, using the union of queries as a common ambient list. The fresh critic independently suggested uniform mass within each original leaf.

All 51 test trees over five-bit assignments matched explicit enumeration. Raw length failed in 22. Even asking one question again in only one child can change the sum. A draft opened Classical locally and shortened the displayed axiom name, so the final source uses open scoped Classical for the standard spelling.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3623 from 2ed0a0dc84b9cb4564f35dac4404522c60cbc3cf9294381197d5b3ed71136f59 to 75fa4ef8706f4bcbec0a8dc7c8f6d66e404836d65bdb037f427cce36ce7a4475. Sync and all 1638 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,360 modules and 5,493 named theorems. Overlapping counts include propext 5,241, Classical.choice 4,748 and Quot.sound 4,981. 247 axiom-free. Five controls passed after a fresh build of 203 modules. The LEAVES.md example returned [2,2,4], [2,3,4], [3,2] and [1,2].

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-leafmass/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/leaf_mass_control.py
    CHECK_CHANGED_FILES="$(vepo ls 75fa4ef8706f4bcbec0a8dc7c8f6d66e404836d65bdb037f427cce36ce7a4475 research/lean)" vepo check

    python3.13 -B research/lean/leaf_controls.py

Next use pointwise comparisons to minimize leaves.
