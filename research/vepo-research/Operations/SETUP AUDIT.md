# Prelaunch audit · 2026-12-19

Three independent setup audits covered terminal launch and resume, telemetry and resource controls, and coordination and exchange. They assessed operating mechanics. No scientific claims were scored.

## Decisions

- Use Astra High for four primary researchers and Sol for two support roles. The available catalog lists these model and effort combinations. No comparative productivity or price advantage has been measured. Global defaults are unchanged. The four research leads can proceed without either support session.
- Use explicit Sol or Luna children and smaller per-launch concurrency limits. The model-selection rule for children is an instruction. It is not an enforced model allowlist. Keep the privilege to expand effort tied to a concrete bottleneck.
- Reject wrong-role prompts at check-in and wrong-thread resumes at launch. Preserve atomic receipts and require recovery from an unknown or moved head. The clipboard and file permissions remain shared.
- Separate lifecycle saves from latest runtime activity. Report missing channels independently. Record malformed events and leave unlinked bypasses unattributed. Limit repeated cloud and Mac probes to the Director. A clean probe exit does not authorize spending.
- Verify complete seal metadata against the release manifest. Stage releases before publishing internally. All four primary reports are required. A support role never counts toward the four.

## Test boundaries

Tools/test_audit.py covers incorrect UUID, role and Delta, malformed receipts, missing channels, bypass linkage and lifecycle timing. Tools/test_setup.py covers role locking, missing or damaged seal, changed report, changed metadata, duplicate release and recovery. Tools/test_sync.py exercises the configured hook handler, explicit sync, native MCP edits and guarded rejection, a disposable lease and bypass events. Tools/test_launch.py runs all six native launch paths without starting inference. Each checks the model and effort arguments, concurrency request, exact run receipt, matching CLI and MCP build and saved data, and unchanged full ref after cleanup.

Dry runs cannot prove live inference routing, automatic hook dispatch, sustained worker attribution or actual thread restoration. Inspect the first live check-in before scaling out. The dashboard counts observed Vepo operations. It is not an inference bill. Cloud spend remains subject to Operations/RUNBOOK.md. The owner continues to manage version pinning and upgrades.
