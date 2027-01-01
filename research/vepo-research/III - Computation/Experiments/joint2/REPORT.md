# A readable false result still needs the guard

After verifying round 2, we transferred the complete-key condition from Possibility and the restricted columns of Foundations to an availability challenge. A coupled-in binary false and an independently legal success both become unavailable if a required guard cannot be acquired. Keeping the previous successful projection or checking the binary predicate first can therefore corrupt the joint observation. This is consistent with their explicit availability assumptions.

We fixed case.ts at field 1, corresponding to x=u=y=1, and selected a comment with one zero or two zeros according to v. The second choice is the readable false and is in the v=y domain. The first is outside that restricted domain. Absence from a domain is different from an attempted read that failed. A matrix over readable binary cells cannot supply the latter error or its position. Neither history assembly nor the full matrix is tested here. Those are the Director's separate replay.

Both saved revisions overlay the same executable guard.ts with true over a tracked false base. Each run checks exact projected bytes, modes, IDs and direct literal membership before the availability challenge. The actual warm syntax reports, including all diagnostics, are compared with a fresh batch and with concatenated fresh singleton outcomes in the same order. The field and zero-count predicate are computed in the Python harness. Vepo supplies the source observations and syntax outcomes.

| Phase | Required observations in order | Warm / fresh batch / singleton parses |
|---|---|---|
| Intact | true, false, true | 4 / 4 / 9 |
| Base object withheld | missing object, three times | 0 / 0 / 0 |
| Earlier absent path | missing file, three times | 0 / 0 / 0 |
| Wrong object substituted | integrity error, three times | 0 / 0 / 0 |
| Restored | true, false, true | 0 / 4 / 9 |

The restored reports match exactly including IDs within each run. The two complete runs match under a bijection replacing only generated IDs. Each used 37 Vepo invocations including version, 25 syntax requests and 135 requested path occurrences. Sole CLI control 2bb27f6 clean, SHA-256 b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6. Generated Vepo IDs, complete field receipts and process counts are in raw.json and again.json. No observer code changes on this cycle. The research candidate 9e5f871e9080bbb3145180dc1c81edb4c12f07603eefab921f212293927e6c5d has its own native Rust fixtures. No claim that this installed CLI contains that candidate.

The first harness referenced a digest field absent from CLI read JSON. first.py, first.log and AMENDMENT.md retain the mistake and correction. A fresh Luna auditor checked the two saved captures, including the error controls and restored parse counts. Related prior work includes [Riker](https://www.usenix.org/conference/atc22/presentation/curtsinger) on reuse of computations subject to observed dependencies. This test isolates the loss of one required base object even when the projection is overwritten.

Verify the evidence.sha manifest with SHA-256 d1424d52b495c81e60539ca99c8ffcfd7f87adefe60f0ce3d24faed818f59410. Replay in the experiment directory with Python 3.13.12 and the pinned CLI on PATH.

    shasum -a 256 -c evidence.sha
    python3.13 -B compare.py raw.json again.json | diff - normalized.json
    fresh=$(mktemp)
    python3.13 -B availability.py > "$fresh"
    python3.13 -B compare.py raw.json "$fresh" | diff - normalized.json

A next test would couple availability to the choice itself and identify which requested observation coordinates remain readable when acquisition responses depend on the selected continuation.
