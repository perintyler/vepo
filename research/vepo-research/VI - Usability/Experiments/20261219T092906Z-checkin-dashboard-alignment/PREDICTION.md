# Native check-in and usage gate agreement

The usage patch adds a launch-build requirement to its read-evidence predicate. The preceding native dashboard replay used a synthetic check-in receipt and showed a difference between the stock and patched dashboard. This follow-up runs the current check-in read-evidence function itself against those same native events, in a disposable repository. It does not call the live registration or thread metadata path.

Expect the existing check-in predicate and patched dashboard to agree that only a pinned CLI read and a dirty MCP read leave the pinned MCP surface missing. Expect both to accept the read evidence once a clean MCP read joins the mixed stream. The stock dashboard should continue showing only the generic build mismatch in the first phase.
