2026-12-19T16:28:31Z
# Independent paper challenge

Costs are paper analysis only. Inference usage is unknown. No builds, tests or native calls.

Treat a path as unresolved until its record or its failure payload is obtained. For the minimax problem, submitted occurrences equal the compulsory m acquisitions plus an overhead of q−1 per failed query of length q. The count of compulsory acquisitions includes failures. The success allowance is k, including terminal responses that still return all records with a syntax issue. A failed query resolves exactly one path even when its identity certifies a healthy prefix.

## Exact adaptive strategy

Let E(m,r,k) be the minimax overhead at m unresolved paths, with r remaining failures allowed and k successful calls available. Clamp r to m at every state. Then E is zero for m=0. It is infinite for m>0 and k=0, since the all-healthy completion of the unresolved paths is always possible. For k≥1 and r=0 it is zero. Otherwise
```
E(m,r,k) =
  min over 1 ≤ q ≤ m of max(
    E(m−q, min(r,m−q), k−1),
    q−1 + E(m−1, r−1, k)
  ).
```
The optimal total is n+E(n,min(d,n),k). Select a minimizing length and update m, r and k from the actual reply. This chooses group sizes after both types of reply and uses the optimum over fixed chunking as an upper bound. The optimum can strictly improve on any fixed partition retried in place. For n=7, d=3, k=2, start with three paths. After success there are four unresolved, and collecting them with one available success costs at most 3+2+1 extra. After failure the opening charge is two, and two balanced triples on the six remaining paths contribute at most four extra for the remaining two failures. The total overhead is at most six. A fixed 3+4 partition can pay 3+2+2 extra with two failures in the larger group and one in the smaller group. In a fixed partition with a group of size at least five, three failures in that group cost at least 4+3+2 extra.

For the lower direction, the adversary can fail the first submitted unresolved path or declare the whole query healthy. On this restricted response tree every remaining path has unknown availability, and each terminal history admits a completion with at most d failures. Independently unknown payloads force each acquisition. Repetitions of resolved paths cannot help on the restricted tree and can be simulated from cached answers, so it suffices to count distinct unresolved submissions. This gives the recurrence as a lower bound. For the upper direction, ignore prefix certificates, remove only the failed identity and apply the same minimizing policy. Every failure position gives exactly the same count-state transition. Hence silence about healthy records is essential, and learning a healthy prefix cannot lower deterministic minimax cost. On individual instances prefix information can change the best grouping and can avoid resubmitting known-healthy paths on probes aimed at finding failures. Such paths still must be included in a successful reply before termination. Including a certified healthy prefix on every retry is unnecessary unless dictated by the remaining success allowance. For k=1, every next call must include all unresolved paths because its success branch must finish.

## Bounds and constants

Balanced fixed chunks give E ≤ min(d,n)(ceil(n/k)−1) for n>0. A failure charges at most the original chunk size minus one, with repeated failures in a chunk reducing the later charge. For k=1 the exact cost is the sum of n−i for i=0 through min(d,n−1), since after learning the final unresolved failure no success is needed. For k≥n the exact cost is n.

For any 0≤r≤min(d,n), a useful lower bound is E(n,d,k) ≥ max(0,r((n−r)/k−1)). At state (m,r,k) use potential r((m−r)/k−1). When q≥(m−r)/k, the first-failure transition covers the potential decrease with overhead q−1. Otherwise q<m−r, so a success does not clamp r. For k>1 that transition leaves potential at least as large. For k=1 a success with q<m−r leaves unresolved paths and no success allowance, so that action is inadmissible. The potential is nonpositive when r=0 or m=r. Induction, or the recurrence with the stated boundary values, finishes the bound. Using r=min(d,floor(n/2)) and the compulsory n establishes the predicted uniform order for 0≤d≤n. When d>n, the correct parameter is min(d,n). In the regime d+k=o(n), the total is n+nd/k up to relative o(1) in the overhead for d>0. The displayed lower on overhead loses d(d/k+1) in that regime, and the balanced upper is at most nd/k. Dense failures or a success allowance comparable to n require the recurrence or tighter bounds for an exact constant.

All results concern deterministic worst-case submitted occurrences and a fixed oracle with first-failure feedback. Neither request parsing, actual per-path attempts, emitted bytes nor elapsed time follows from the occurrence count. A randomized expected-cost lower bound would need a different argument, since the first-path adversary can depend on the query. A shared prerequisite failure, correlated failure reports or additional accessible state can change the game.
