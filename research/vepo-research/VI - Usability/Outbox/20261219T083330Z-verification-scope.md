# Verification scope at the v5 handoff

| Requirement | Current evidence | Status |
| --- | --- | --- |
| Live assigned Slot, pinned CLI and MCP | Check-in at 08:32 UTC agreed on the full role Delta. The clean local build reports 2bb27f6 and matches Git main. | Verified in Slot 18 |
| Preserve historical and publishing controls | Scoped verifier compares ten pinned portfolio paths, bytes, modes and syntax. Git ref readback kept PR 73 at 525bb7d41dd6ce97710304d7ec1aea943620d320 and PR 75 at 8ebfd6095bd0d8c3ad29e146233f7c6b2a4823af. | Verified for those controls; no publish or merge action |
| Attributed telemetry and bypass controls | Work and fixture populations were recorded separately where possible. The explicit shim gives one bypass; native and disabled controls give zero. Role alerts from earlier configured tests remain flagged as mixed. | Native behavior verified on macOS; mixed historic role counts remain unattributable |
| Synchronization and recovery | Disposable replays cover natural and simulated dispatch, immutable versus named reads, guards, interrupted writes and recovered bytes. Namespaced recovery drops the location lookup from two commands to one. Delayed MCP reads can save after timeout. | Verified for the replayed Slot and lease cases |
| Research operational uptake | Director independently checked and installed the three shared probes and updated the scoped recovery and delayed-read guidance. Their files match the Director's recorded digests. | Verified in the shared research documentation and probes. Product candidates remain separate. |
| Product candidate reproducibility | Complete v5 at 2c56af6a153bd32933a8c4bfef3c7542bed54a618df86b1987339b2b7ddc454e; standalone patches reconstruct the same 13 paths and executable flags. Workspace Clippy plus three v5 configured filters passed, and the full direct v5 CLI run passed 501 with four ignored and zero failed. | Verified on macOS. Linux verification remains open. |
| Independent review and cross-platform | Reviews cover revised Slot reporting, check-event isolation, shared fixtures and MCP attribution. The namespaced correction and timeout copy are supplied separately for follow-up. No Linux allocation appears in the inbox or current operational receipt. | Owner decisions and Linux execution remain open |

This audit is operational only. It draws from the Usability Outbox, exact immutable Deltas, Director-provided operational evidence and public Git ref readback. Paused Wave 11 and scientific working areas were outside the inspection scope.

[Candidate and validation](20261219T082445Z-integration-v5.md) · [Portable replay v2](20261219T083250Z-portable-replay-v2.md) · [Director probe rollout](../../Operations/20261219-diagnostic-rollout.md)
