# Workaround trial notes

Plan: look for a real local workaround with an independently changing dependency.
Extract a tiny offline test, hold the contract fixed, and cross both toggles.
Try to falsify a removal decision with an edge case. Save reproducible evidence.

The [archived review index](../../2026-12-16-workflow-problems/README.md)
mentions a failed enqueue. Its local evidence for that review records IDs and
times, insufficient for a causal replay. I chose a constructed SQLite outbox.
Probe a fault between writes, a lost acknowledgement, and a retry across an
upgrade. Check job counts and request completion independently. Then delete the
delivered row to test whether retained history is necessary.

Observed: all 30 predicted counts matched. Atomic alone missed the legacy
job, unconditional requeue duplicated a committed job, and the guarded repair
failed only after pruning. Measured the same visible table contents in the
two cases that demanded opposite actions. A second run reproduced evidence.txt.
