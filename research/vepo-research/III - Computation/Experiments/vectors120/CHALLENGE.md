# Independent paper challenge

2026-12-19T16:44:22Z. Paper only. Inference cost unknown.

Let (n>0) rows each have one class on each of the same (p>0) paths. Let (C_j) be the number of classes on path (j), (C=sum_j C_j), and (C_j(A)) the set represented among active rows (A). Use the cover118 independence assumptions for private gates and unknown class payloads. A call requests one common path for an arbitrary nonempty subset of rows. Count distinct submitted row-path positions with multiplicity across calls.

## Exactly (p) calls

A state with a single active row forces an observation of every one of its (p) classes. If the first call omits a row, choose that row as the sole active row. The entire first vector then returns private errors, so the remaining (p-1) calls cannot supply all its classes. This argument applies to the first action of any deterministic policy, including when every class appears on several rows. A hard bound holding on every execution of a randomized policy obeys the same argument with its randomness fixed.

The first call must therefore submit all (n) rows on its chosen path (j). In the all-active state, it acquires precisely the (C_j) first-path class payloads, and all other classes independently require at least (C-C_j) more positions. The lower bound is attained on every state by acquiring one active representative per needed class on every remaining path. The sharp worst case under the (p)-call cap is
$$
n+C-max_j C_j.
$$
The lower bound uses an adversarial gate mask to constrain the first action and a different mask to count its worst-case positions. All singleton outputs and independent unknown class values matter to both steps.

## One spare call

Choose a set (S) and two distinct paths (a,b). Call (a) on (S) first. Then call (b) on every row outside (S) and on one known active row of (S) for each class of (b) seen among the active rows of (S). This guarantees each class needed by an active row is acquired on (b), even if every untested row sharing a class of an active row in (S) fails its gate. Repair missing classes of (a) in one call and use one representative vector per other path. Skip empty vectors. For the actual active set (A) the cost is
$$
n+|C_b(A\cap S)|+|C_a(A)\setminus C_a(A\cap S)|
  +\sum_{j\notin\{a,b\}}|C_j(A)|.
$$
This is an upper bound for the (p+1)-call minimax problem. The two-vector part can pay for a known-active representative even when a newly tested row would have supplied the same class, so this formula alone gives no optimality claim.

A strict, sharp worst-case improvement is possible with full path incidence. Take two paths, three rows with distinct left classes and one shared right class, and three other rows with one shared left class and distinct right classes. The shared class on each path is disjoint from its three individual classes. Two calls require ten positions in the worst case. With (S) equal to the first three rows, the schedule above uses at most eight positions in three calls. The all-active instance has eight independently unknown classes and requires at least eight positions under any call budget. In the doubled grid of grid119, choosing (S) to have one row in each left class and a single common right class gives a ten-position worst case for this particular schedule. Both initial rows can be disabled while the remaining rows still represent both left classes. This matches the two-call worst case and leaves the three-call optimum for that fixture open in this challenge.

## Multi-path requests

An unrestricted request that returns the individual result of every submitted path can obtain all singleton outcomes in one call, including gate or file failures if its return contract retains them. A native request that returns only the first error and discards partial records is a different oracle. In the all-healthy state one multi-path request can expose every class, invalidating the all-active transcript argument that each remaining path costs another call. For worst-case calls a separate argument is available if each path of one active row can independently fail with an unknown error: each request reveals at most one of those errors for that row. If the first request omits a row, making it the sole active row with every class failing again forces (p) later calls. This argument does not force a singleton first request or establish the singleton-vector probe formula in an unrestricted oracle. Any submitted-position comparison must count paths supplied after an error as submitted and distinguish them from observed results. If the unrestricted contract permits independent path lists per row, a common first path is also no longer built into the call.
