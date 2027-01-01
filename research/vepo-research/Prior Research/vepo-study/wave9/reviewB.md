# Unit B static review

All five implementations group prefixes by destination, apply the correct cost/value dominance and smallest-mask tie break, and use storage driven by reachable candidates, independent of the numeric budget. At a given destination, extending two prefixes by the same suffix preserves dominance and the numeric order of their masks. Pruning over-budget prefixes is sound because edge charges are nonnegative.

- **B02 — Accept.** Coalesces equal costs during expansion and sorts distinct costs per destination. Valid tests exercise arbitrary edge order, sparse state IDs, a merge tie, separate destination frontiers, and 2,000 layers with a huge budget.
- **B03 — Reject pair.** The implementation meets the frontier contract. It materializes candidates before coalescing them, builds a source index each layer, and redundantly prunes the final frontier. The F-only fixture violates the two-choices-per-source requirement. The primary fixture exercises two tradeoff points at the budget boundary and has no dominance or budget-exclusion case.
- **B10 — Accept.** Coalesces during expansion, prunes per destination, and returns early once the frontier is empty. Valid tests exercise an intermediate merge and tie, preservation of a separate destination's eventual tradeoff, verdict filtering, budget equality, and 2,000 layers.
- **B16 — Accept.** Coalesces during expansion and prunes by increasing cost. Valid tests cover sparse state IDs, tie breaks, negative values, equal-value dominance, and a 2,000-layer mask with its highest bit set.
- **B23 — Reject pair.** The implementation meets the frontier contract, with extra candidate storage before coalescing. Every nonempty test graph omits at least one required choice for a reachable source, and the constant-verdict test passes a tuple as the budget. The first expectation also assigns mask 1 to the cost-2 point, whose two choice-0 edges produce mask 0 even on the supplied graph.

No submitted code or tests were executed.
