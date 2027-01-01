# Delayed release on a checkout reassigned to another Delta

The pinned CLI and sync-only candidate accepted a stale WorktreeRemove hook containing the retired lease's environment. Both captured the replacement's pending edit and closed its lease. The fixture reused the same physical path for two named Deltas with different lease sockets. It observed the replacement ref through the operation log and read captured bytes only through the full revision ID.

The release candidate `6c2e7fb65a39960064c0c699ca394c0ff4efcf36a2785d2feb8984e050c77ae8` applies the existing Slot binding guard before release. Both retired cases, including the checkout symlink, preserved the replacement's ref, edit and live lease. Current and path-only hooks each captured the edit and closed the lease.

The exact configured gate passed formatting, workspace all-target Clippy and one regression. The direct lifecycle suite passed 36 cases. Patch and receipts are in this directory. The later same-Delta control showed that a reopen can keep both the checkout and socket path while changing daemon identity. That case is tested by the generation follow-up.
