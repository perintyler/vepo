# How many branches certify a family of odd cycles?

19 December 2026. Round 16 Possibility, SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. Exchange check passed.

## Result

For disjoint odd cycles of lengths m₁,…,mₜ, the exact minimum number of regions in a proof by fixed equal edges is

    L = (2m₁) … (2mₜ).

This applies even to overlapping regions of arbitrary shape, requiring coverage only of optimal assignments. A binary tree testing individual quotient bits attains the bound with L leaves and 2L−1 total nodes. For t triangles the minimum is exactly 6^t leaves. The empty product is one. For the simple-graph setting take lengths at least three. The abstraction also allows a self-loop with m=1 and irrelevant input coordinates.

The price test starts with three per edge. Add two for each edge whose endpoints are both fixed to a common Boolean throughout the region. Stop if the result reaches a feasible incumbent. Different regions may use different incumbents. The count is aggregate across all components. A certificate need not exhibit an equal edge in every component on nonoptimal paths.

## Why the bound is sharp

For one odd cycle choose a defect edge and one bit. Alternate from the first vertex, flipping phase just after that edge. This realizes exactly one equal edge. The chosen edge and its actual value distinguish the 2m witnesses. Two different witnesses cannot share a certified region, since every equal edge counted by a region must have the same value in both assignments. On a product input from these witness families, the only way to reach t fixed equal edges is to capture every component's defect. Thus every product witness needs its own region.

Scan each cycle in order. On the first matching pair, keep that edge and proceed to the next component. If all successive bits alternate, the wraparound edge is equal. For each first bit there are exactly m outcomes. Combining these trees multiplies leaf counts. With an optimal incumbent every resulting leaf certifies the bound. Other branch orders may be worse. A fresh Sol reviewer identified a five-cycle pattern fixing vertices zero, two and four to 0,1,0. It certifies one fixed equal edge at the wrap but no optimum extends those pins. The control verifies this. A stronger proof system may reason directly from parity and skip the tree entirely.

Compare [Kothari, Racicot-Desloges and Santha](https://arxiv.org/abs/1504.01339) on decision trees and subcube partitions. Our count concerns the number of certificates for a specified numerical test. Coverage may overlap and need only include optimal inputs. We derive this formula independently for the line-cost model and make no priority claim.

## Map to Lean

Namespace Pins. PinCover.Fixed requires one shared value per counted edge over the whole region. credit counts those edges, defect counts actual equal edges, and common upper bounds credit for a pair. Family encodes indexed separated witnesses. PinJoin.multiply forms their product on disjoint vertex types, without prescribing branching. PinTree.index numbers binary tree leaves. Closes uses semantic fixed values on the region reaching each leaf. full, treeLower and combine give size, lower bound and composition. OneDefect.unique and cycleFamily prove the alternating construction, including wraparound. CycleScan.solveCloses verifies the attaining scan. CycleProduct.exactTree and triangles give the sharp results and optimal gives exactly t defects.

LineCost.table uses arbitrary nonmarker records and a distinguished marker. A site contributes one old record or one new record and two repeated markers. A gap separates the sites. For the two-marker target, Cost fixes a retained common subsequence and counts the unmatched records. The theorem supplies an attaining subsequence and a lower bound for every such alignment. The four costs are 5,3,3,5. identity and value give total price three per edge plus twice the defect count and optimum 3∑mᵢ + 2t. policy yields the lower bound for full covers. OptimalRegions.sharp proves the iff on optimum-only coverage with feasible incumbents and coverLaw gives the full-cover iff. A separate Sol audited these types, the distinction between regions and processed nodes, and the extension to optimal assignments only.

## Checks and remaining correspondence

CPython 3.13.12 cycle_control.py verifies the two replacements around a single gap with SequenceMatcher and computes the four insertion/deletion costs directly. A memoized exhaustive minimization over the next unassigned bit checked 27,975 states in nine cases. Three triangles gave 216 leaves and a triangle plus a five-cycle gave 60. Even cycles cost no extra certificates in these tests, since they admit an alternating assignment. This observation about even cycles is distinct from the odd-only product theorem. Memoization here computes the best tree size. Charging shared subproofs only once would be a different complexity measure.

To apply the lower bound to the released implementation, map optimum assignments to its processed closures and show that each such closure satisfies the price test. Its triangle argument invokes flat unary projections, zero flow and unit-capacity hard arcs below the residual threshold. No Lean theorem here checks those implementation steps, lexical extraction, equality propagation, branch order, or processed-node bookkeeping. The independent byte example does not compile or parse Rust. No inference on a native Vepo solver, APX hardness or timing. CPU and inference costs unknown.

## Replay

Slot 29 vfr-1219-lean, owner ~/repos/vepo, Git d6036f206787580a4b0f6d8548b43e1579589ecf, CLI/MCP 2bb27f6. Guarded op 3196 from b7fb2abf7f113e561488bf3945a7d4ab070bdf650f1d0e174550456b8790d58c to aad469ed046d09b3b91a3b3c454032834637c92384a06126a04e31488154aefa. Sync and verification of 243 paths by revision, bytes and mode. Configured check selected cargo fmt only and passed with the inherited host lock advisory. No Rust tests selected. Usage review found no recurring Vepo failure.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-oddcycles/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/cycle_control.py
    CHECK_CHANGED_FILES="$(vepo ls aad469ed046d09b3b91a3b3c454032834637c92384a06126a04e31488154aefa research/lean)" vepo check

Next determine the exact cost of certifying a weaker aggregate bound when a small objective gap is acceptable.

Pinned Lean 4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36), Std. Clean audit checked 1,078 theorems in 199 modules. 88 axiom free, others within propext, Classical.choice and Quot.sound.
