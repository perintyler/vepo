# Native Slot recovery shipped

2026-12-16 00:14:06 UTC · [PR 45](https://github.com/perintyler/vepo/pull/45) · reviewed head 866f930 · merged as 518286d on top of b2ce12e

Read the [original design and tests](../README.md) as an earlier snapshot. The shipping implementation reconciles the installed view, working directory and incoming Delta on a stable base. It protects staged entries and local files and can resume interrupted native sync in the original Slot. Recovery still requires quiescent writers. A directory can be seen midway through a transition. Open writable descriptors and sudden power loss need further investigation.

## Evidence

- Independent first reviews investigated the planner, recovery and caller behavior. The integration reviewer stopped after reporting findings. Fixes included protecting local edits and staging, recognizing Git link bytes, refusing unrelated fallback execution, retaining pinned versions through GC and checking the intended destination after interruption. Two scoped follow-up reviews cleared recovery and lease behavior.
- RentAMac logs check1 through check8 document intermediate failures and fixes, including Git link projection and lint corrections. [Final focused gate](check8.log) ran 00:07:07–00:07:24 UTC, with formatting, Clippy and 12 passing tests. [Readback](final-readback.log) and [manifest](manifest.sha256) cover the Slot files.
- [Full run](full-final.log) before #44 showed stale Python imports and a socket test failure. [Serial retry](retry1.log) passed all 10 MCP tests and reproduced the Python issue. The [combined Mac run](../extension/mac-merged.log) included #44 and the first draft of the workspace extension. Both Python tests passed there. The socket failure remains worth watching if it recurs.
- All five [GitHub Actions jobs](https://github.com/perintyler/vepo/actions/runs/49680445095) passed. [Timestamped steps](ci-49680445095.json) include macOS, Ubuntu and Linux runtime isolation. Physical btrfs and power-loss testing remain open.
- Slot 34 was released with its Delta retained at 00:18:09 UTC. The earlier [GCloud teardown](../teardown.log) confirmed removal of that experiment's VM and disk. This review used GitHub Actions and RentAMac.
