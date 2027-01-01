# Partial parent graphs

Use a common order of IDs, a fixed visible list and two directed edge lists (child, parent). Supply the edges that are certain in lo and all possible edges in hi. Check graph identity, ordering, completeness of hi and truth of lo independently. The checker cannot infer these from a distance table.

Import RangeReplay and open Envelope, Envelope.AuditWalk and Envelope.Interval. Call oneBook lo hi ids (readBook upperBundle) with one accurate sparse shortest-distance sheet per visible ID in hi. Use the format in WALKS.md and range_audit_control.py. The audit is on the interpreted book. Use the separate structural checker when extra or repeated bundle keys matter.

* none rejects inclusion or the upper certificate.
* some true gives one scored history class throughout the interval, including all pairs under legal separated extensions (allHistories).
* some false means the endpoints disagree. For an explicit distinguishing test provide a checked lower book to decideHistory (distinguishes). If edges are correlated the endpoints might be impossible. In that case ambiguity in the interval alone leaves the actual family undecided.

For each visible source x the test asks which candidates can win after some visible suffix of [x] with at least two inputs in total. Repetitions count. Each such candidate must still have a walk in lo at its shortest upper distance. This condition is exact. Extra hidden distances may change. Use robustSheet for the stricter question of preserving an entire lower sheet under inclusion. No performance bound is assumed.

On stable shared requests the upper graph decodes answers from a world's entire status schedule once oneBook succeeds. Endpoint status equality alone cannot exclude an intermediate refusal. See RangeReplay for readiness, capacity and weight premises. World-dependent tie policies are allowed on that restricted domain.

    python3.13 -B research/lean/library.py check Envelope.Interval.reuse
    python3.13 -B research/lean/range_controls.py

The second command uses a disposable repository. It removes a parent link only from a projected graph in memory. A matching change to its certificate passes the audit for that projection. No claim about actual content IDs surviving edits, safe deletion, or completeness of stored links follows.
