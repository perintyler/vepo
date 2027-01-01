2026-12-19T13:32:05Z

# Independent packet budget challenge

Paper only. Inference cost unknown.

Let P count all physical attempts already paid, including buffered successes and failures. Let Q be the proposed packet of distinct exposed unpaid roots. Treat both existing reusable attempts and Q as paid when counting the serial continuation. For completion w, let L(w) count serial proposals through the first failure or proposal cap K, whichever stops the serial run. Include the failed proposal when it is reached. Let C(w) count serial proposals in that prefix covered by paid replies or packet replies. Any earlier attempts that cannot be reused contribute to P but never to C(w).

After dispatch, a serial continuation that reuses the paid replies needs exactly L(w) − C(w) more physical attempts. Its final physical count is P + |Q| + L(w) − C(w), and its excess over the actual serial prefix is P + |Q| − C(w). These are completion-wise lower bounds because the packet has already been attempted and every uncovered proposal in the prescribed serial record needs its reply. Validation and acquisition precede dispatch as assumed. This calculation uses a ledger distinct from the serial record.

**Exact universal test.** Construct w+ by giving every unknown region its full singleton success completion and keeping all buffered replies. Construct w− by failing the first unknown root reached by serial traversal, if one is reached. If a known failure, exhaustion or the cap stops the traversal before any unknown root, use that fixed prefix for w−. Admit Q exactly when both inequalities hold:

- P + |Q| + L(w+) − C(w+) ≤ K.
- P + |Q| − C(w−) ≤ B.

This assumes the physical cap is also K and the serial reference stops at K proposals. If these caps are separate, keep the serial cap in the definitions of L and C and use the physical cap on the right of the first inequality.

**Physical cap proof.** In DFS order each untouched unknown region contributes a contiguous block. When its root succeeds, the block starts with that proposal, covered precisely when it is in Q, followed by uncovered proposals. No already paid reply or other exposed packet root lies inside that untouched region. First replace a failure in an unknown region by a full successful subtree. If the failed proposal was reached, its contribution has the same paid status in the replacement, and additional proposals can only add nonnegative uncovered work before the cap or next failure. Then enlarge each successful block to its full singleton length. Every extra proposal is uncovered and displaces at most one uncovered proposal at the cap. A fixed buffered failure that shifts later can only preserve or increase this count. Equivalently, the count on the truncated traversal does not decrease under insertion of uncovered positions prior to its stopping position. These changes attain w+ and prove maximality. Paid buffered failures still terminate the reference traversal when reached and contribute zero to uncovered demand.

**Excess proof.** The serial prefix through the first reachable unknown root is common to every completion. If the root fails, that prefix is the entire record. All other completions cover at least the same paid positions. If the traversal stops before reaching any unknown, the relevant prefix is fixed. Thus w− minimizes paid coverage. Minimizing length alone would be insufficient without this common-prefix argument.

**Boundary checks.** A paid buffered failure before every unknown makes both serial extrema the same fixed prefix. A paid buffered failure after the first unknown can be reached and reused in a short successful completion, or fall beyond the cap in w+. It never counts as unpaid demand. Any buffered work beyond the realized stop contributes to the excess just like an unused packet reply. Packet roots beyond the stop are still fully charged at dispatch. Exact logical records, including the terminal failure or next-limit vector and path, must be reconstructed in DFS order. If the observable contract also requires the physical dispatch trace itself to equal the serial attempt trace, extra or reordered attempts violate that stronger contract even when these two count inequalities pass.

The inequalities concern existence of a valid continuation after the packet. Continuing serially with buffer reuse attains the stated completion-wise counts. Further speculation needs its own admission check against the updated state.
