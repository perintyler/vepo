# The large fixed optimum is 253

For 2^121 groups of 128 paths each, a fixed schedule needs 253 calls and an adaptive one needs 165. The 88-call difference is now kernel checked in one model. In fact for g≥1 groups of width d≥2, at any budget n<2d a fixed schedule works exactly when n≥d and

    g ≤ binom(n−d, floor((n−d)/2)).

At n=2d this formula already fails in general. Three groups of two paths fit in four calls although the formula allows only two. No claim about the general optimum at larger budgets.

## Where the extra lower bound comes from

Round 9 Foundations SHA-256 a4c2f422442e02f32552452b67881b085dc5a69593149effdb6104d17983f312, manifest fff367a3f1dd0166e0c8ef9fd8c9d640107aca7a0b3add5b91035514e526a595. The release used omissions and all requests containing one chosen path to obtain the lower endpoint 252 for the large example. The key improvement is to exclude exactly d reserved rows before doing the set-pair count.

The product and loss family are identical to FiniteCalls.GridCost. FixedCover.Feasible uses Receipts.Recover with one arbitrary subset per request index, all fixed in advance. No loss or one damaged group with exactly one survivor. Each success returns all requested independent stable named Boolean labels. Each failure returns only anonymous erasure. FixedCover.sufficesOnly states the criterion in terms of coverage. Every live path under every allowed failure must occur in a successful request. Their union identifies the live set, and a missing label defeats any decoder by flipping its value.

Reserve a distinct request for each path of group i in which it is the only local path requested. This is necessary to read it when it alone survives. Let A_i be the requests omitting i, B_i the nonempty local requests outside the reserved d. Extra singleton appearances belong to B_i too.

Omissions.avoids proves that for each path x in i and each other group j some request includes x and omits j. Otherwise x must occur in d different requests, each a local singleton for a different survivor in j. Another d−1 requests are required as private witnesses for the other paths of i. At n≤2d−1 these exhaust the budget. Every request touches i. Reversing the roles now forces every request to touch j as well. Reapply the equality case for each path of i. Any request touching that path has to be a singleton in j. But then two distinct paths of j each require d disjoint appearances to handle the d possible survivors in i. This contradiction includes the endpoint n=2d−1.

For A_i to miss B_j, each path of j would therefore need to use its reserved request to avoid i. All d such requests would be disjoint from the d reserved in i, impossible. Thus all ordered cross intersections hold. FixedLower.cross and splitCount give disjoint pairs with total size n−d.

PairsInequality.bollobas is a reusable Lean proof of the [Bollobás set-pair bound](https://www.math.ucdavis.edu/~deloera/MISC/LA-BIBLIO/trunk/Bollobas/Bollobas.pdf#page=21). It uses an integer form of the permutation argument. A pair of sizes a,b carries weight q! divided by binom(a+b,a), where a+b≤q. Expose one ground element x first. Drop pairs with x in B and erase x from every retained pair. Cross intersections persist. When at least two pairs remain, each A is nonempty. Summing the transformed weight over all possible first elements gives precisely the original weight times the ground size. Thus induction bounds the total by q!. Balancing factorials proves that the largest binomial coefficient is the middle one. Apply this to q=n−d.

Layer.code enumerates equal-weight words, proves their cardinality by Pascal's recurrence, and proves distinct such words have a 1 against a 0 in both directions. FixedLaw.make requests each position across all groups and uses the remaining calls for whole groups selected by code bits. This is the released construction. Padding and the kernel comparison

    binom(124,62) < 2^121 ≤ binom(125,62)

give largeFixed for every n. FixedLaw.gap compares adaptive and fixed recovery on the same grid at the same budget.

## Sharpness and controls

FixedBoundary.boundary assigns the six distinct two-element subsets of four requests to six paths arranged in three pairs. Every possible failure removes a single path. Each other path has a request outside the failed one's support. This disproves extending the formula by one call at the smallest allowed width. The Python provider verifies 35 constructed middle layers over 1,207 worlds. Of 46,656 assignments of two-element supports to these six paths, exactly 720 succeed. All 10,800 with one duplicate fail. No native-provider correspondence assumption. Like the prior result this concerns stable anonymous erasures and unrestricted subsets. Real errors or partial labels can change the contract.

A fresh Sol critic independently ruled out inclusion of the omission sets at the endpoint, observing that this alone leaves an antichain on too many coordinates. The stronger reserved-row argument supplies the missing count. A separate Sol type audit confirmed the reduction, direction of the ordered intersections and exact grid thresholds. Costs unknown. Draft proof corrections involved a dependent induction hypothesis, complement equality of finite indices, and distinct decidability instances for negated predicates. The final checks use only Std and the pinned kernel.

## Replay

Owner ~/repos/vepo, Slot 29, base d6036f206787580a4b0f6d8548b43e1579589ecf, clean CLI and MCP 2bb27f6. Guarded op 3136 on vfr-1219-lean from 23677c252245e2ecc1a98baf37bd1a46657dac002f75b9242528ce97c0337904 to fa388296c30505a44f9040e0d462e0aea7c85d28acc3748cae203e41f9a1699f. All 106 files matched by bytes, mode and full ID. Configured scoped check selected only cargo fmt, with the existing host lock warning. No Rust tests selected.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 9
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-fixed/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/fixed_control.py
    CHECK_CHANGED_FILES="$(vepo ls fa388296c30505a44f9040e0d462e0aea7c85d28acc3748cae203e41f9a1699f research/lean)" vepo check

Fresh Lean 4.37.1 replay of 76 modules and 482 named theorems. 48 axiom-free. Overlapping counts propext 434, Quot.sound 401 and Classical.choice 380. fixedLaw, gap and boundary use these three, fixedFrontier uses none. Next examine the Round 10 stable-color shift with more general diagnostics. Public Round 12 verified.
