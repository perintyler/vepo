# Current acceptance evidence for Vepo usability

The objective covers the assigned research Slot, attributed telemetry, synchronization and bypass controls, independently tested improvements, and preservation of research and owner controls. These checks distinguish deployed research monitoring from local Vepo source candidates.

| Requirement | Evidence at this milestone | Status |
| --- | --- | --- |
| Assigned Slot and owner pin | The first MCP read and check-in agreed with the exact role Delta. The installed CLI reports clean 2bb27f6, matching Git main at its full revision. The scope verifier returned ten exact portfolio files and the assigned ref. | Verified in Slot 18 |
| Research blindness and protected refs | The evidence comes from authorized operational summaries, our own fixtures and the scoped immutable-control verifier. Public readback keeps both protected PR heads at their recorded revisions. Paused Wave 11 remains outside the inspection scope. | Preserved in this work |
| Attributed telemetry and missing evidence | Live usage separates events by emitting build. The check-in and dashboard native control distinguishes a dirty-only MCP read from successful evidence on the launch build. Current shared source and test digests match the Director's independently verified rollout. | Deployed by the Director |
| Bypass interpretation | Enabled shim, native ripgrep and disabled shim produce the expected separate controls. Retained Slot environment can emit bypass records after a verified normal release. The live cohort links one pinned event to ls and eight dirty events to init or new. Lease state and intent need separate evidence. The shared guidance now records that boundary. | Verified natively and deployed as guidance |
| Synchronization and recovery | Native controls cover shell and patch replay, actual Code Mode dispatch, explicit sync, direct MCP updates, stale guards, independent guarded workers, cold lease start and recovery of interrupted edits. A named MCP lookup can itself checkpoint, and a timeout can be followed by a save. | Verified on the scoped macOS replays |
| Measurable product changes | Namespaced orphan lookup fell from two commands to one. The mixed-build check no longer leaks Cargo test events into the operational stream on the candidate. Hook replays preserved all twelve replacement leases against retired callbacks, and both launcher and captured-command interruptions preserve edits on the lease-continuity candidate. | Verified on exact local candidates |
| Independent challenge | Director reviews cover the revised Slot report, shim and launcher probes, check isolation, attribution, hook routing and lease process-group semantics. The 49-case hook archive and its member hashes were checked independently. | Source and artifact review recorded |
| Reviewable combined candidate | All 13 files and modes were reproduced through the three patch stages. The exact candidate passed formatting, workspace Clippy, one configured regression, both portable replays and the full direct CLI suite with 503 passed, four ignored and zero failures across 43 binaries. | Verified on macOS |
| Linux and rollout decisions | Both queued archives match their accepted digests and manifests. The latest operational receipt has no posted spend evidence. The installed pin continues to be owner-managed. | Linux allocation and product rollout remain open |

The direct signal fixtures use real Vepo commands and disposable process groups. They cover group-directed signals, startup retry and explicit sync, with no session-wide or cgroup-wide claim. The dashboard's dirty-build alert remains visible. Its breakdown identifies emitters and cannot establish operator intent.

[Startup and combined candidate](../../Outbox/20261219T095019Z-lease-continuity.md) · [Captured-command interruption](../../Outbox/20261219T095318Z-captured-run-interruption.md) · [Worker and dispatch controls](../../Outbox/20261219T074505Z-checkpoint.md) · [Actual Code Mode checkpoint evidence](../../Outbox/20261219T080325Z-mcp-save-attribution.md) · [Shared monitor review](../../../Independent%20Verification/20261219-usage-build-counts.md)

## Full package gate on the exact combined Delta

The direct macOS run used `cargo test --locked -p vepo-cli` without a test filter in the candidate's materialized Slot. Both Cargo build directories pointed to private scratch. The checkpoint before the run confirmed the full combined Delta ID and zero lifted changes. The exact suite included the capture, lifecycle, publication-race and CLI/MCP interoperability tests. The separate configured check still ran one targeted regression and workspace Clippy.

The next verification that can change rollout scope is a Director-allocated Linux build and replay, or a new attributed incident. The current macOS and shared rollout evidence supports owner evaluation now.
