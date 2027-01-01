# Delayed hook against a reused warm Slot

A prior attribution handoff flagged old notification cwd after Slot reuse as a separate case. Compare a stale env-bound hook context captured from A with the current env-bound context of B after normal warm Slot release and reuse. Both use the real CLI hook entry point with the same cwd payload. The fixture keeps autosave off, records B's ref from the operation log before any named read and preserves the new bytes afterward.

Prediction from the current resolver: the first hook may use the reused physical path and checkpoint B even when it inherits A's Slot environment. A correct env-bound write should not advance B's ref. The current context should still checkpoint B. Path-only hook events are a separate, intentionally supported entry point without the earlier lease's identity.

Scope is one remote-free temporary repository, two sequential private Slots, reusable on the pin and the exact v5 candidate. Exit on failed ownership or reuse assumptions. No change to global hooks or runner configuration.
