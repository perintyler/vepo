# Delayed release hook against a reused Slot

The sync guard covers the native checkpoint hook. WorktreeRemove resolves the same physical path and then requests final capture and lease release. Predict that the existing release hook still ends the replacement lease and captures its pending edit when the retired binding accompanies the reused path.

Use two sequential local leases in a remote-free temporary repository with autosave disabled. Compare retired, current and path-only bindings in separate fixtures. Observe the second ref through the operation log, read captured bytes at the full immutable ID and inspect lease inventory without a named read. Preserve the prior sync-only candidate for comparison.
