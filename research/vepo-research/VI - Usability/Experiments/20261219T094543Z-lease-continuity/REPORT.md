# Combined lease continuity and hook ownership candidate

A debug native control stopped the Slot launcher after lease registration and before the CLI acknowledged it. With the prior hook build, the launcher group's SIGHUP terminated the original lease. Retry started one replacement. With the process-group fix, the original daemon survived and retry reused it. Both replays ended with exactly one reachable lease and the expected unchanged Delta. The control debug startup routine matches pinned upstream byte for byte. [Startup comparison](../20261219T094459Z-lease-start-interruption/REPORT.md)

The same startup behavior held on the combined candidate. It also kept a background lease reachable after a hangup sent after startup, and explicit sync and readback saved the pending file. The foreground control continued to share the caller group and release normally. These fixtures use group-directed signals. The independent review of the standalone patch confirms the change is limited to internally spawned background daemons and direct PID timeout cancellation is retained. [Independent review](../../../Independent%20Verification/20261219-background-lease-group.md)

The new candidate is `vfr-usability-lease-continuity` at `b5b3beaff0cce4684ed88227cfb24b7a894c4c46089f255c5782878df19c5e52`. Its macOS binary SHA-256 is `1d2e4969eb5426a56501e8dfcda5ddb9f7770c75a9a99afaaeace5e79031bb0a`. It applies the standalone background process-group patch over the already reviewed hook-routing candidate. All 13 saved files and executable flags were reproduced at each stage from exact upstream `2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c`.

Apply the patches in this order in a disposable checkout.

1. `integration-v5.patch` in the portable hook companion archive yields v5 at `2c56af6a153bd32933a8c4bfef3c7542bed54a618df86b1987339b2b7ddc454e`.
2. `hook-ownership-from-v5.patch` in the same archive yields hook routing at `7f51b3483bd7d7737298400fe79bc76919e313e0a23ce06449f55cbce428df37`.
3. The standalone `lease-process-group.patch` yields this combined candidate.

The exact combined direct suite passed 37 lifecycle and 49 publication-race cases. Both launcher hangup comparisons and the foreground control passed. The existing hook and v5 portable runners passed 49 and 10 cases respectively against the combined binary. These runs were local to macOS. The existing Linux queue still names the original v5 and hook archives. This combined candidate is an owner evaluation target with the final standalone patch as an incremental change. Roll back the last change by selecting the saved hook-routing Delta.

The exact configured check passed formatting, all-target Clippy for the seven workspace crates and exactly one selected process-group regression.
