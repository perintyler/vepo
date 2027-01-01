# 266. Exact minimum tradeoff for a six-bit energy

20 December 2026 UTC. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. 

Possibility asks how to derive local factors without enumerating masks in long files. Map LF records injectively to CutModel.Records.Word letters. A Residual.Site reads one free Boolean index and chooses one of two words. Identical choices model fixed text. Concatenate selected words in file order and allow a decision index to recur. The target and file boundaries are fixed. Energy is unit insertion/deletion distance, source length plus target length less twice the longest common subsequence score, certified by Alignment.costLaw. All assignments of the free indices are allowed after equating copies.

After the first cut attempt, a solver may specialize decisions and try again. PairwiseCost.Ready is the base class. A leaf needs a sum of integer tables of two original variables and a switched cut. M227–231 prove the executable criterion. The input is one such modeled file with arbitrary shared choices. For an engineer-facing account see ADAPTIVE.md.

Compare [Backdoors to Tractable Valued CSP, §3](https://arxiv.org/pdf/1612.05733#page=6) for strong backdoors and bounded branching, and [Kolmogorov and Zabih, §§4–6](https://www.robots.ox.ac.uk/~cvrg/trinity2005/kolmogorov_zabih_pami04.pdf#page=6) for the graph-cut criterion. The base class here tests the complete cost after pinning. Interactions across different sites may cancel. A single file may use an arbitrary number of choices. Compare [Samer and Szeider on backdoor trees](https://ac.tuwien.ac.at/files/pub/SamerSzeider08b.pdf) for counting leaves in SAT. Compare [Demirović et al., MurTree](https://arxiv.org/abs/2007.12652) for simultaneous depth and node constraints in optimal classification. A binary tree has one more leaf than internal nodes. Here the base class consists of switchable pairwise costs. The question is how few physical labels permit incompatible depth and leaf optima. GUARDS.md gives a general reduction and a witness on at most eleven physical labels. SIX.md explains the direct six-label witness.

Fresh Sol challenge and independent Sol source audit covered M264–268. All costs unknown. The proofs concern the ordered model. M268 separately tests LF persistence and recomputation. No native solver, file-size optimality, runtime or priority claim.

## Machine checked

SmallProbe gives a necessary check for three free labels. Mixed differences must be static and a nonzero triangle must have even parity of positive signs. At depth zero a failed check scores 33. At an internal node score one if all child pairs sum to two, otherwise the smallest sum capped at 33. SmallLower.lowerScore proves a lower bound on structural leaves against all valid plans within depth. A valid leaf passes on all descendants by closure. Irrelevant queries can be dropped. This does not claim general exactness of the numerical test.

SmallTable.testSix returns six at depth three. Independent table recognition gave the same six first sums [36,66,66,6,6,34] with nine quadratic restrictions rejected by the sign test. SmallVerify.verified separately checks static differences and a supplied flip assignment as sufficient certificates. SmallLeft and SmallUpper prove explicit depth-three and depth-four plans with six and five leaves respectively. A deeper plan needs at least five leaves by its depth. SmallFrontier.sixFrontier gives the complete upper-budget relation. The auditor distinguished the necessary probes from sufficient upper certificates.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3626 from cd3142a3be09cdba6f9dc9098adfdff101bcb6b5b0ca4f9fdbe1364f8fd1a44d to e15d9eb73ef80951b48b949e8a6bc949597777003144c8e2ad0f3853c545a1a6. Sync and all 1682 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,389 modules and 5,574 named theorems. Overlapping counts include propext 5,320, Classical.choice 4,822, Quot.sound 5,057. 248 axiom-free. Five controls passed after fresh build of 232 modules. SIX.md returned [17,34,6], [3,6,4,5], [36,66,66,6,6,34] and 6.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-sixexact/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/six_certificate_control.py
    CHECK_CHANGED_FILES="$(vepo ls e15d9eb73ef80951b48b949e8a6bc949597777003144c8e2ad0f3853c545a1a6 research/lean)" vepo check

    python3.13 -B research/lean/six_controls.py

Next encode the table with few clauses.
