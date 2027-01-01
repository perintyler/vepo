2026-12-19T16:53:04Z
# Exact request bound with one private edit

Let the p paths have edit group sizes s₁ ≤ ⋯ ≤ sₚ, including zero sizes if present. A row in group j has an independent private class at path j. All rows outside group j share the same unchanged class at path j. Assume independent unknown row gates and class payloads, one path per vector, and exact singleton results. Let

    d = min { t in {0,…,p} : s₁ + ⋯ + sₚ₋ₜ ≤ t }.

For a nonempty row set the exact minimum worst-case request count among policies that attain the position certificate on every snapshot is **p + d − 1**. In particular 2p−1 is sharp over all incidences, and it holds exactly for incidences with minimum group size at least p. For two rows per group, d = ceil(2p/3). For one row per group, d = ceil(p/2). An empty row set needs zero requests.

## Position certificate and lower bound

Each disabled row needs one gate probe. Each active row needs its private class, whose probe also witnesses that row's gate. Each shared class incident to an active row needs one probe. These obligations require distinct positions, so the certificate is n plus the number of needed shared classes. A certificate-optimal policy cannot repeat a shared class probe at two active rows.

On the all-disabled transcript, each request can include at most one previously untested row outside the requested path's own group. Otherwise both such rows could be active with the same history, and the request would spend two positions on one shared class. After t requests at most t groups have had their edit path queried. If t < d, at least p−t groups have not, and those groups contain at least s₁ + ⋯ + sₚ₋ₜ > t rows. At most t of those rows have been tested as backups, so at least one row has never appeared. Apply this after d−1 calls and change just one untouched row to active. The first d−1 responses are unchanged, and all p classes of the sole active row still require a request at their respective paths. Therefore at least p+d−1 requests are required.

## Matching strategy

Select the d largest edit groups and schedule one request on each of their paths. Assign every row outside those groups to a different scheduled request as its backup. This is possible because at most d such rows exist. Until the first active response, each request probes the requested path on its own whole group and its assigned backup, if any. All rows will have been tested by the end of this schedule if it runs through.

Suppose the first active response comes at request t, and choose one active row a from that response. Stop the schedule. For each remaining path, and also for any prior path still needing work, process its outstanding positions in one vector as follows:

- Include all untested rows in the path's own edit group and any known active row still needing its private class there.
- At every path other than the edit path of a, request any still unseen shared class from a.
- Process the edit path of a last. By then all rows outside its group have known gates. If any of those rows are active and its shared class is unseen, include one of them as the shared witness.

Skip empty vectors. Here an unseen shared class on a path other than the edit path of a is necessarily required, since a is active. The finish uses at most p requests and each charged position witnesses a distinct certificate obligation. If t < d the total is at most p+d−1. If t=d, every row has a known gate at the end of discovery, and the discovery path has no outstanding position. All active rows in its own group just supplied their private classes, and its only possible active row outside the group was the backup, which would already have supplied its shared class. The finish then uses at most p−1 requests. If no row is ever active, the d initial requests finish the snapshot.

The proof counts submitted positions including disabled-row probes, and each vector can be formed from a known incidence and past outcomes. The lower bound applies to deterministic policies and to randomized policies under a hard per-execution request and position guarantee.

Costs: paper proof only. Zero Vepo launches, tests, fixture submissions, rented compute, and web requests. Inference cost unknown.
