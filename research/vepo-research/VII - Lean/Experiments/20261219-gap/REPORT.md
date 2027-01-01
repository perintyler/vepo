# The price of leaving a gap

19 December 2026. Extends Round 16 Possibility, SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. Uses the preceding odd-cycle proof model and its independently verified record prices.

## Decision rule

Take disjoint odd cycles of lengths mᵢ. Count every edge of cycle i with the same nonnegative integer multiplicity wᵢ. A region of assignments certifies an edge when both endpoints have a common fixed bit across the whole region. Given an aggregate quota r of certified edge occurrences, the exact minimum number of regions is

    min ∏ᵢ∈S (2mᵢ) over subsets S with ∑ᵢ∈S wᵢ ≥ r.

The same bound is attained by a binary tree that chooses S in advance, examines only selected components and scans each until its first equal edge or the wraparound. No adaptive choice of components, overlapping covers or coverage restricted to the product witnesses can improve the threshold. The empty selection costs one. Quotas above the sum of weights are infeasible.

To certify an incumbent within additive gap d by the fixed-edge price test, use quota max(0,∑wᵢ−⌊d/2⌋). The threshold is existential over feasible incumbents. An implementation with an unnecessarily high incumbent may need more work. For t unit triangles this is exactly

    6 ^ max(0,t−⌊d/2⌋).

Allowing a single price unit saves nothing. When a triangle remains, two units remove a factor six. On a weight-one triangle plus a weight-two pentagon the thresholds at gaps 0,1,2,3,4,5,6 are 60,60,10,10,6,6,1. For quota two, greedily starting with the cheapest component forces both and costs six times the optimum.

## Why a fixed choice suffices

Give each cycle its uniform list of 2m single-defect witnesses and use their Cartesian product. A nonempty region on this sample can pin at most one equal edge per cycle. If it pins one, its projection contains only a single witness for that cycle. The product of the sizes of the projections bounds the number of product witnesses in the region. Hence the number covered times the price of scanning all credited components cannot exceed the total number of witnesses. From any cover with at most n regions extract a region containing at least a 1/n fraction, giving an explicit selection costing at most n. No distributional assumption is made on the underlying workloads.

Compare [Drucker's direct product and threshold results](https://arxiv.org/abs/1005.0644) for randomized query complexity and decision-tree size. Here the partial target uses an aggregate deterministic fixed-edge test and component-specific integer weights. We get an exact subset criterion and a matching tree for every quota under the stated witness assumptions. No priority claim.

## Lean map

Namespace Pins.Trade. MassCover.pigeon proves the maximum-region count for overlapping lists. WitnessBox.creditJoin makes credit additive on the two projections of an arbitrary predicate. rectangle bounds its count on a product list. OneUnit.Part requires a one-defect separating family of positive size n together with a matching one-credit tree of n leaves before edge duplication. ring supplies these data for odd cycles. exclusive bounds the number of witnesses admitted by a positive-credit region. Arbitrary components do not automatically satisfy these assumptions.

SelectParts defines the disjoint sum and multiplicity graph, proves optimality of all sampled inputs and constructs matching trees from include-or-skip selections. PinBudget.extract proves the product inequality, select finds the subset and law proves equivalence of sample covers, full covers, leaf budgets and subsets. GapPrice.slack relates optimum-only coverage with feasible price witnesses to this quota. step and decideGap prove the include-or-skip Boolean recursion using integer division of the remaining leaf budget. This recursion can be exponential. TriangleGap.same, triGap and split prove the unit thresholds and mixed numerical counterexample.

Weights are literal copies of graph edges. The score is a sum of local insertion/deletion record prices under shared assignment bits, with repeated edges contributing repeatedly. It is not a distance for a concatenation of files. A weight-zero component has no price effect. Use m≥3 in the simple graph setting. No new statement about lexical extraction, solver flow, actual native pruning, or runtime follows. The effect of common subproof caching is separate.

## Controls and review

A fresh Sol critic independently proposed the uniform witness measure. A second Sol reviewed the actual types and confirmed the per-component requirements and slack interpretation. CPU and inference costs unknown. CPython 3.13.12 partial_control.py computed every quota simultaneously by exhaustive minimization over unassigned bit choices, then compared with subset enumeration. Seven panels, 49,573 distinct pin states, including empty input, zero weights, mixed lengths and three triangles. Every root threshold matched. No Vepo operation directly implements the proof model.

## Replay

Slot 29 vfr-1219-lean, owner ~/repos/vepo, Git d6036f206787580a4b0f6d8548b43e1579589ecf, CLI/MCP 2bb27f6. Guarded op 3198 from aad469ed046d09b3b91a3b3c454032834637c92384a06126a04e31488154aefa to 52b30073bc305db2def6b7413c93ac064882dc04fc8d8f55c887572938d76623. Sync and verification of 251 paths by revision, bytes and mode. Configured check selected cargo fmt only and passed with the inherited host lock advisory. No Rust tests selected. Usage review found no recurring Vepo failure.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-gap/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/partial_control.py
    CHECK_CHANGED_FILES="$(vepo ls 52b30073bc305db2def6b7413c93ac064882dc04fc8d8f55c887572938d76623 research/lean)" vepo check

Next return to the Round 2 interface and bound the number of fresh names independently of query arity.

Pinned Lean 4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36), Std. Clean audit checked 1,113 theorems in 206 modules. 88 axiom free, others within propext, Classical.choice and Quot.sound.
