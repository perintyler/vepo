# Independent paper challenge

2026-12-19T17:01:02Z. Evidence from the prospective overlap125 plan and private124 report. Inference count unknown.

## Projection condition

For a fixed epoch, the observed gate outcomes and chosen class representative must determine each projected active singleton outcome. For the proposed direct reuse, this means that every active member's normalized outcome is the same as the active representative's, with any recipient-specific envelope reconstructed correctly. More generally, a known deterministic transformation is enough. This condition applies to success and failure, including diagnostic details, status and mode wherever exposed. The gate must remain recoverable from a discovery probe even when the path fails. Disabled rows receive their own gate outcome, and the scheduler must assemble results in singleton order. The relevant observations must stay consistent throughout the epoch.

This is a within-class condition. It requires no independence across classes and no particular storage layout. A common missing object can make several classes fail in one epoch without affecting projection. Equal object IDs or matching failure categories alone are insufficient if other dependencies or row-specific diagnostic details change the outcome beyond what the scheduler can reconstruct.

## Counterexample to a storage-independent lower bound

Take one row with two private paths and a private gate. Both paths read the same blob and have fixed, known modes and identical deterministic reporting after stripping their path labels. The only unknown path state is whether the blob is present. If present, both paths return success. If absent, both return the same missing-blob failure with the corresponding path label. The complete two-path outcome, including those labels, follows from one probe: it reveals the gate, and for an active row its result determines the other path's result. The policy is correct for every snapshot in this correlated model, including the restored and disabled states. Its worst case is one position and one request. The independent-class formulas give two positions in the active case and two requests (p = 2, q = 1).

This falsifies extension of either lower bound to all correlated storage models. The original lower bound remains scoped to its stated independent uncertainty or to models with the corresponding indistinguishable alternatives. A fixture with correlated failures can validate projection at sampled epochs. It cannot establish the lower bound for that storage model, and a dependency found after a probe can justify elision only when the other report is determined by the available evidence.
