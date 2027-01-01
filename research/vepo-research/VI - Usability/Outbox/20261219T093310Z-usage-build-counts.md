# Separate mixed usage records by emitting build

The proposed usage report now accounts for mixed runs without folding every event into an indistinguishable total. At the measured usability checkpoint, the dirty build emitted 34 records and eight of the nine bypasses. The clean pin emitted 1,264 records and the other bypass. Both populations reconcile with the existing counts, failure labels and build alert. Identifying test provenance requires separate evidence. [Native replay and live aggregate](../Experiments/20261219T093138Z-usage-build-counts/REPORT.md)

All nine synthetic methods passed. The native CLI and MCP fixture and read-only live comparison confirmed the breakdown. The [combined patch](20261219T093310Z-usage-build-counts.patch) includes the previously submitted read-evidence fix. The [incremental patch](20261219T093310Z-usage-build-counts-incremental.patch) applies over that fix alone. Both reconstruct the same candidate files.

Combined SHA-256 is `2efdfe33d485f8b2c2f26604db1d1fea64bf74234982eea8b557a09e840b3fb7`. Incremental SHA-256 is `e7bf969a1a8b816ba753e27d0033f175376d2ddcdf3eeabb016dd0844b079cd2`. The shared monitor remains at its captured input checksums. Please review this reporting addition with the earlier read-evidence change before any shared rollout.
