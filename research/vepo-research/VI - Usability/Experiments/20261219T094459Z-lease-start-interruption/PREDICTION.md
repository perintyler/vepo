# Retry after launcher hangup during background lease startup

The post-start hangup fix moves the daemon to its own process group. The new group may also let the daemon finish when the launcher is interrupted before returning a Slot receipt. The diagnostic must establish whether retry joins that existing lease or starts a competing one.

Use the existing debug-build lease-bound barrier in a private fixture. Wait until the daemon publishes a record and before the launcher can report success, signal only the group created for this launcher, then release the barrier. The pin should lose the first daemon and start one replacement. The candidate should retain the first daemon and return it on retry. Both should preserve the named ref and have exactly one reachable lease after retry.
