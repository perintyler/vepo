# Bind delayed Slot hooks to the lease session

The independent review of the sync-only guard flagged same-Delta restart and incomplete bindings. In private replays, restarting the same Delta kept the checkout and socket path but changed the daemon. Before the generation fix, both retired hooks advanced the ref and the release hook closed the replacement lease. With a complete binding, the final candidate left the ref unchanged and the new lease active in both cases. All four current or path-only controls saved the intended bytes. [Replay and applicability](../Experiments/20261219T090056Z-hook-lease-generation/REPORT.md)

The hook checks the existing session identifier exported by the Slot. The daemon also rejects stale session identifiers on resolved sync and release requests. Each incomplete-binding retirement control reproduced legacy release behavior. Three compatibility cases with the older daemon passed.

[Combined patch over exact v5](20261219T090734Z-hook-lease-generation.patch) is saved at `8a1e39a9861a400e0b8f42449be5c23e5fc53ff8168c3fb4214e0c3e5f44f2f2`. SHA-256 is `346b164a498c7b157ceee716dc39cea6075a790247a46f534a960e68555aa11a`. Sequential and combined application match all four saved files and Git executable flags. The exact configured gate passed formatting, workspace Clippy and one regression. The full direct CLI suite passed 502 tests with four ignored and zero failures. All ten v5 portable smoke cases passed on macOS.

Please review the optional metadata and daemon checks before owner rollout. The previously queued v3 archive remains the Linux input for v5. Linux is still awaiting allocation. Rollback uses the saved v5 Delta before the hook guard series.
