2026-12-19T17:39:58Z
# Sharp large-row bound for shared path failures

Independent paper challenge. One review, inference cost unknown. Reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Let H(n,p,d,k) be minimax rectangle excess in PLAN.md for deterministic exact policies. Clamp d to p. Let E(p,d,j) be the one-row minimax excess proved by the first-unresolved-path adversary in batch113/REPORT.md. For k ≥ 2,

    min(E(p,d,k−1), n−1) ≤ H(n,p,d,k) ≤ E(p,d,k−1).

In particular, equality holds for n ≥ E(p,d,k−1) + 1. At k = 1,

    H(n,p,d,1) = sum over 0 ≤ i < d of [n(p−i) − 1].

## Upper bound

Run the optimal one-row policy on a fixed scout row with allowance k−1. It returns every failed path's shared error and every healthy scout cell. One rectangle gathers every healthy path on the other rows, if there are any healthy paths. Each gathered cell has unit submission cost. The scout's one-row excess gives the rectangle excess. At k = 1, query all rows and all paths whose failure has yet to be reported, removing the newly reported path after every failure. A failed query with i paths already removed contributes n(p−i) − 1 excess. A successful query gathers the remaining cells exactly once.

## Lower bound for k ≥ 2

Take a rectangle policy with worst-case excess B < n−1. Call an actual success or a repeated report of a known failure a slack call. Each other call obtains one distinct required failure report. Every completed transcript allows at most k slack calls. In the simulated transcripts below, every fixed failed path has already been reported. Paths designated healthy are consistent with all responses so far. No unresolved path has occurred in a successful rectangle or in a tested prefix that certifies its health.

A prefix of such a transcript with an unresolved path, fewer than d failures, and k−1 slack calls is impossible. Extend the prefix by making all unresolved paths healthy. The remaining call allowance is one since every current failure has already been reported. The next rectangle must cover all n rows for each unresolved path, since none of their payloads has been collected. Making one such path failed is a second admissible extension of the same prefix. The same query fails and contributes at least n−1 excess on that extension. Indeed all its submitted positions except the first report of a failed path are excess even if every later acquisition has unit cost. This contradicts B < n−1. The all-healthy continuation also rules out any prefix with k or more slack calls and an unresolved path.

Simulate the rectangle policy as a one-row policy. Take the unresolved paths in its next ordered query before the first known failed path, or throughout the query if there is no known failed path. If this ordered list is empty, simulate the rectangle response using the designated statuses and fixed mock cell payloads. If the list is nonempty and there is failure capacity, submit it as the next one-row query. Against the batch113 adversary there are two branches.

- The first unresolved path fails. Designate it failed and report it as the rectangle's first failure. The one-row excess is the list length minus one, at most the rectangle's submission volume minus one.
- Every path in the list is healthy. Designate them healthy and simulate the corresponding rectangle response. The rectangle either succeeds or reaches a previously reported failed path, so one slack call pays for one one-row success. The one-row query itself contributes zero excess.

Consequently the one-row excess along each simulated branch is at most the rectangle excess. Every simulated rectangle prefix extends to a fixed valid snapshot by keeping the statuses assigned so far and choosing the others consistently. Cell payloads can be fixed arbitrarily for the simulation while the one-row policy retains the actual reports it receives.

Before any simulated one-row success there were at most k−2 slack calls by the impossible-prefix argument. Thus there are at most k−1 simulated successes. If the last allowable failure is discovered with some paths unresolved, the rectangle prefix immediately preceding that new failure also had at most k−2 slack calls. Append a single one-row success on all remaining paths, at zero excess. With d = 0 this single success can be used immediately. Empty remaining work requires no query. The simulation therefore realizes a legal one-row decision tree for the two branches used in the batch113 lower-bound recurrence, with at most k−1 successes and excess at most B. That recurrence gives B ≥ E(p,d,k−1).

## Lower bound for k = 1

After i distinct failures along a first-position-failure adversary branch, fix the rest of the paths healthy. Every unresolved path still needs its entire column and the continuation has just one call available. Thus the next rectangle must include all rows and all unresolved paths, and it must succeed on this continuation. Instead, if i < d, fail its first path. This extends the same transcript and costs at least n(p−i) − 1 excess. Iterate to i = d. The argument includes d = p, where the all-healthy continuation is needed only before the last failure.
