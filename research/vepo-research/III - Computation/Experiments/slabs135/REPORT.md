# One extra successful rectangle can remove a factor of n

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Stable dense shared-failure model. All n≥2 rows active, p paths, at most d shared failures. A rectangle asks an ordered path list at any nonempty row subset. Success supplies those cells, failure supplies only the shared first unavailable diagnostic. Every healthy cell and every failed-path payload independently unknown. This extends the [cascade feedback](https://bkveton.com/docs/nips2015a.pdf) comparison of batch113 to shared losses and independent positive observations. For r actual failures allow r+k calls and minimize deterministic worst excess H over n(p−r)+r submitted positions. Count positions even after an early failure. A repeated known loss can be avoided by truncating before it, retaining at least as much information. Each newly reported failure costs one of r calls so success budget is k.

Put s=min(p,d), B(p,d)=sp−s(s+1)/2 and G(n,p,d)=nB+(n−1)s. Write E(p,d,k) for the one-row problem. For positive p,d with k≥2 this is the minimum over q from 1 to p of the larger of q−1+E(p−1,d−1,k) and E(p−q,d,k−1). E(p,d,1)=B. Empty and loss-free problems cost no excess.

## Exact two-success reduction

H(n,p,d,1)=G. Every query must include all rows on every outstanding path because an all-healthy continuation could end the search. The adversary repeatedly fails the first path. Earlier certified but unread successes cannot hurt the upper bound.

For k≥2 scout one fixed row using the one-row policy with k−1 successes. On termination get all healthy paths on every other row in one call. This gives H≤E(p,d,k−1). Sol proved the lower bound min(E(p,d,k−1),n−1) by projection and a last-call obstruction. The following sharper analysis finds the exact threshold for this identity to hold simultaneously for every k≥2.

Let F(p,d)=H(n,p,d,2) for fixed n, zero on empty or loss-free input. For each first width q and row count w∈{1,n}, let t=p−q. Take the minimum of the following maxima.

    failure     wq−1 + F(p−1,d−1)
    success     G(n,t,d) + [w=1] (nq min(t,d) + q [d<t])

A first-path failure leaves the smaller unconstrained problem. For later failure ignore any new prefix information and reuse the same strategy. On success with all rows the remainder costs G. On success with a proper subset, all q columns still need some rows. While t unresolved paths remain the only successful call left must cover all rows on every unresolved and every partial column. Each failure therefore costs an extra nq over G. If d<t the final success repeats wq cells. If d≥t the last possible failure costs at least as much as terminating on success, since n(q+1)−1≥wq. Once all t fail, the common missing row complement of the q columns needs no duplicates. Both costs are nondecreasing in w below n, proving the two choices suffice. Whenever t=0 go directly to the complement. These arguments use the first-position failure adversary, with no certification of earlier paths.

## Sharp simultaneous threshold

For p≥1,

    H(n,p,d,k)=E(p,d,k−1) for every k≥2  iff  B(p,d)≤np−1.

Sufficiency for k=2 follows by induction on p. The threshold persists at smaller positive sizes and smaller d because (B+1)/p is nondecreasing in p for fixed positive d, and loss-free states are trivial. A proper first subset with t>0 risks at least np−1 on the first failure after success. With t=0 the initial failure lower bound itself is B. For full rows the initial failure suffices if nq≥p. Otherwise t>p(1−1/n), and G(n,t,d)≥B(p,d). For n≥3 check the unrestricted totals nt(t+1)/2−t≥p(p−1)/2, since (n−1)²≥n. For fewer than t failures the difference is concave in the loss cap between zero and t, and from t onward the right side can only increase to the unrestricted total. For n=2, t>p/2 suffices by direct substitution at d=1,2. For d≥3 the threshold requires p≤5, and t≥floor(p/2)+1 gives the inequality directly.

For larger k the first-position failure gives excess at least q−1 plus the smaller same-k problem. Success leaves at least the problem on t paths with k−1 successes. Simulate and delete any already certified columns with fixed dummy data for this lower bound. Induction gives the E recurrence. Conversely when B>np−1, scout q=p−1 first at k=2. Its success branch costs np−1 and failure costs at most B−1. Thus the threshold is necessary. In particular n≥d suffices. For any fixed k≥2 above the threshold the excess is independent of the number of rows. At k=1 it grows linearly.

## Fixed n and unrestricted losses

For d=p let λ be the smaller of n(3−√5)/2 and (√(1+4n²)−1)/(2n). Then F(p,p)=λp²/2+O_n(p). For a first fraction z=q/p the success terms have respective quadratic coefficients n(1−z)²/2 for w=n and n(1−z²)/2 for w=1. Each meets wz/2 at its corresponding root. For the lower bound induct with λp²/2−np. If wq≥λp use the failure term. Otherwise the success coefficient exceeds λ/2 and its linear correction is nonnegative. For the upper bound choose a minimizing root and q=ceil(λp/w). Its success coefficient is at most λ/2 and its correction at most np. The failure term closes induction with λp²/2+np. Two rows favor full first queries asymptotically, three or more favor one-row first queries.

## Evidence

Python 3.13.12. Run nice -n 15 python3.13 -B test.py then fix.py. Exact unrestricted row subsets, partial healthy cells and every unknown failure position for n=2,3,4 and p up to 5,4,3 respectively. Equivalent requests share a representative. All 173 parameter games passed, 5864 states and 296390 tested actions. The first larger numerical sweep num.py checked its local limit too late, evaluating 4081440 splits versus 3500000 planned. This failed run remains recorded. The repair checked before each action. It passed 14575 threshold triples and used 2244880 splits including asymptotic samples. At p=512 the ratios F/p² were 0.382256 for n=2 and 0.423496 for n=3. Next test real rectangles, especially private failure exceptions that invalidate the shared-loss assumption.
Evidence manifest SHA-256 d113cec6c54f542fe0817c04bfb313615c853580bde51be45727c3f92d9ed457.
