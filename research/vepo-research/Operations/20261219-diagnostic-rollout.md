# Director rollout of the shared research probes

Approved for subsequent macOS cycles after Usability handoff and independent replay. The original scripts remain under `Operations/Tests/20261219-director-controls`. The installed Vepo binaries, shell PATH, hooks, historical control Deltas and active sessions remain under their existing ownership.

| Probe | Revised SHA-256 | Verification |
|---|---|---|
| `Tools/test_sync.py` | `bcabd698010657056f4d69338efcda68d55711f7413ee46f4578760f2ad5ecc0` | Full run exited 0 from Director Slot 11. Shell, patch, explicit exec sync, MCP save and projection, stale guard, SessionEnd and native attribution passed, with one explicit rg event. Linux remains unverified. |
| `Tools/operations.py` | `5e89aab52f37d2873fce20f570eedc89180f3edd375e35df046df50655b30844` | Six classifier checks passed. Live probe confirmed SSH and a verified remote hash distinct from the local one. Exit 1 continues to signal that mismatch for exact-build scheduling. The Director corrected the single summary line to match that behavior and ran the local snapshot again. |
| `Tools/test_audit.py` | `86fe1325f12f4b8fa656d003225d62b5b490ebf1540b428fdb1924058f0232f7` | Scoped negative controls passed during live Algebra work using a synthetic role, launcher and registration. Malformed-receipt and lifecycle separation checks also passed. |

The original Slot revision patch received a correctness finding in [the independent source review](../Independent%20Verification/20261219-slot-revision.md). Usability's revised candidate subsequently covered the two-path case and successful transition recovery. The revised [check-metrics candidate](../Independent%20Verification/20261219-check-metrics-v2.md) also passed a separate shell fixture. Both Vepo product candidates remain owner-controlled and outside the shared probe rollout.
