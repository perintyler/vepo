# Minimax batching for all-or-first-failure reports

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. One stable snapshot. n distinct individually demanded paths, common prerequisites healthy, at most d≤n unavailable. Query an ordered group of q remaining paths. It returns all q file records including syntax issues if readable. Otherwise it returns only the identity and payload of the earliest failure. Earlier paths are known readable but their records are still unknown. This resembles [combinatorial cascading feedback](https://bkveton.com/docs/nips2015a.pdf) with deterministic unknown records and an exact completion objective. Every failure and every healthy record has independently unknown payload. This is the current-snapshot promise of compose112 without training interventions.

For k≥1 allow r+k calls on an instance with r failures. Minimize submitted path occurrences. Let E(n,d,k) be minimax occurrences beyond n. Empty input has E=0. For n>0, k=0 is impossible as the all-healthy instance is allowed. When d=0 or n≤k and k≥1 no excess is needed. Clamp d to n. Otherwise

    E(n,d,k) = min over 1≤q≤n of
        max{ q−1 + E(n−1,d−1,k), E(n−q,d,k−1) }.

Submit q, removing one failed record or q returned records, ignoring any certification of earlier readable paths. At most k successes are allowed when all r failures must be collected. For necessity the adversary either fails the first unresolved path, leaving all others unresolved, or certifies the whole group and returns its payloads. This creates a consistent fixed instance against a deterministic strategy. Resolved successes can be simulated. Truncation before a known failure discloses at least as much on the unresolved prefix and costs no additional call. This adversary may force very few actual acquisitions when failures occur first.

Balanced groups retried after each loss give excess at most d(ceil(n/k)−1). Sol proved a matching sparse lower bound. For any r≤d take potential r((n−r)/k−1). If q≥(n−r)/k a first-position failure covers the potential drop. Otherwise a success leaves at least the old potential, or is infeasible at k=1. Thus excess is at least the initial potential. Taking r=min(d,floor(n/2)) gives Θ(n(1+d/k)) total including n. For d+k=o(n) and d positive the excess is asymptotic to nd/k. Sol gives a strict improvement over any fixed partition at (7,3,2).

## Sharp constants for unrestricted failures

Set F_k(n)=E(n,n,k). Let a₀=0, a_k=(a_{k−1}+sqrt(a_{k−1}²+4))/2 and c_k=1/(2a_k²). Then

    c_k (max(n−k,0))² ≤ F_k(n) ≤ c_k (n+k)².

At k=1 all remaining paths must be queried at once in case all succeed, giving n(n−1)/2 excess. For k≥2 use c=c_k=c_{k−1}(1−2c)². For the lower bound let u=n−k>0. If q−1≥c(2u−1), the failure branch plus the inductive bound c(u−1)² suffices. Otherwise n−q−(k−1)>(1−2c)u, so the success branch suffices. For the upper bound with n>k let v=n+k and take q=ceil(c(2v−1)), which lies in [1,n] since c≤c₂<1/4. Failure costs at most c(2v−1)+c(v−1)². On success n−q+k−1≤(1−2c)v. These give the bounds by induction. Fixed-k excess is asymptotic to c_k n². From a_k−1/a_k=a_{k−1} the squared increment is 2−1/a_k² between one and two. Thus a_k²=2k−Θ(log(k+1)), and for growing k=o(n), excess is asymptotic to n²/(4k). A short algebraic induction for Lean.

## Evidence

Python 3.13.12. Run python3.13 -B guess.py then python3.13 -B test.py. The tempting sum of floor((n−i)/k) from i=1 to d overestimates at n=5,d=3,k=2, predicting four excess instead of three. Both complete runs checked 103423 schedules each for all n through ten, k=1 to n, d=0 to n and every admissible failure subset. Maximum submitted count attained the recurrence and calls respected the allowance. A second unrestricted recurrence through n=256 and k=32 checked the inequalities. At n=256,k=2 it gives 12437 excess versus 32640 at k=1. Planning work is additional. Attempted paths, byte volume and latency require separate analysis.
Evidence manifest SHA-256 d163db3e992f3406e32b200d7e4154e6be59082f64f7a51be887346562f381f0.
