# 235. A separate obstruction at each internal node

20 December 2026 UTC. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. 

Possibility asks how to derive local factors without enumerating masks in long files. Map LF records injectively to CutModel.Records.Word letters. A Residual.Site reads one free Boolean index and chooses one of two words. Identical choices model fixed text. Concatenate selected words in file order and allow a decision index to recur. The target and file boundaries are fixed. Energy is unit insertion/deletion distance, source length plus target length less twice the longest common subsequence score, certified by Alignment.costLaw. All assignments of the free indices are allowed after equating copies.

After the first cut attempt, a solver may specialize decisions and try again. PairwiseCost.Ready is the base class. A leaf needs a sum of integer tables of two original variables and a switched cut. M227–231 prove the executable criterion. The input is one such modeled file with arbitrary shared choices. For an engineer-facing account see ADAPTIVE.md.

Compare [Samer and Szeider, Backdoor Trees, 2008](https://ac.tuwien.ac.at/files/pub/SamerSzeider08b.pdf) for binary branching to tractable classes in SAT, including the leaf-count view of fixed sets. Related work extends strong backdoors to [valued CSP](https://arxiv.org/abs/1612.05733). Here membership is semantic for the entire residual energy. Branches may use different decompositions and different flips. The goal is the exact attainable relationship between worst-case query depth and fixed-set cardinality for this leaf criterion. No component splits or preprocessing outside the leaf test are assumed. The generic tree-count argument is elementary. The file realizations and certified transformations are the focus. No claim of priority.

These are formal and finite model tests. Native Vepo readback was separate in M217. No native extraction or optimization, timing, or runtime guarantee. Costs unknown.

## Machine checked

In Adaptive.Sharp, label ignores the input tree labels and uses each node's preorder rank j to allocate a fresh selector 3j and two private bits 3j+1, 3j+2. bill charges only on the chosen path. For local bits s,a,b the surcharge is 2sa(1−b). This choice retains an interaction of −2s between a and b. The alternative signed construction −2sab first compiled and is preserved in signed.log. The change permits one short clause per node in M237.

AdaptiveEasy.ready certifies that pairwise submodular inputs admit a cut. Each selector pin leaves such a surcharge. validLabel handles the sum of the path cost with any pairwise submodular background. Conversely, difference detects any untouched active triple even against an arbitrary pairwise background. The background interaction cannot vary with s. requiredHit forces a hit in the root block. nextReady lets us also fix the selector to the observed answer. Induction in trailLaw forces at least one bit per visited block. Any fixed set must cover all blocks since each is reachable. For any competing tree, follow an input reaching the deepest constructed leaf. Its route must hit each of the corresponding blocks. mandatory and deep give the two lower bounds. The proof never requires the chosen bit of a hit to be the selector.

The initial positive-triangle proposal was superseded by a simpler cubic obstruction. A fresh Sol challenge independently proposed gated products and the full range of tree shapes. A separate type audit and later compact-construction audit checked both cost variants. On the complete depth-two tree, 512 paths and costs, 1,536 private differences and 36 failed fixed pairs matched separate calculations. Inactive triples have zero interaction.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3614 via 2b518867256358adefb11ac6d51fd155e6d1ca0959bcddc87aa6e7781e9a73bf then 3615 from b2b1d45076aa5a56589b14004780054d08be514987547d06ade7c2cb7d799c30 to 3f92a9629debf29288e85634755b8a079be4020675b4a39c931e2f95ecff53ce. Sync and all 1554 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,304 modules and 5,275 named theorems. Overlapping counts include propext 5,027, Classical.choice 4,555 and Quot.sound 4,772. 243 axiom-free. Six controls passed from a fresh shared dependency build of 147 modules. ADAPTIVE.md gave false, some 1 and some 2. The first replay compiled everything but the prior audit.py assumed one physical line per axiom list. See 20261220-compacttree/RECOVERY.md and wrapped.log for the failure on Sharp.localBill. Two declarations reproduced it. The corrected parser checks entire reports in order, accepted the original log and rejected six malformed or unsafe controls. The second op changed only audit.py. Clean replay and all checks repeated. Use older saved revisions when checking the earlier audit.py digest. An exploratory vepo ls --json flag was unsupported. Reads and path comparisons used supported commands.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-triangles/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/adaptive_hit_control.py
    CHECK_CHANGED_FILES="$(vepo ls 3f92a9629debf29288e85634755b8a079be4020675b4a39c931e2f95ecff53ce research/lean)" vepo check

    python3.13 -B research/lean/adaptive_controls.py

Next determine every attainable pair of optimal budgets.
