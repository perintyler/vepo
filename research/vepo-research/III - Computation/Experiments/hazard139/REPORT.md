# The hazard of an early success

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. In the private [cascade feedback](https://proceedings.mlr.press/v37/kveton15) model a row has p independent fair availability bits. Each requested list returns the first unavailable path and its error, certifying earlier statuses only, or all file records in full including syntax diagnostics. Every singleton report is required. Payloads independent of untested bits. On every instance with r losses allow r+k calls. Minimize expected submitted positions. Every loss requires one failed reply, so at most k successes are allowed. Truncate before a known failure, which can only reveal more on the preceding prefix and consumes no more calls. Drop repeated cells within a list and known completed records.

## Exact planner

Let u statuses be unknown and h healthy records known to be required but still unread. The minimum mean V_j(u,h) has j successes left. V_j(0,h)=h for j≥1. One success forces every outstanding position on each call since the all-healthy continuation could end discovery. Thus averaging (r+1)(u+h)−r(r+1)/2 gives

    V₁(u,h) = (3u²+5u)/8 + h(u+2)/2.

For j≥2 choose q unknowns and t pending healthy positions, 0≤q≤u and 0≤t≤h, with q+t>0. Their interleaving does not affect cost. Minimize

    q+t + 2^(−q) V_{j−1}(u−q,h−t)
        + Σ_{i=1}^q 2^(−i) V_j(u−i,h+i−1).

The unexposed statuses remain independent. Thus this counts all useful actions exactly. Only t=0,h need be tested. For q>0 the optimization over t is concave by induction in (j,u) and takes a minimum at an endpoint. For q=0 taking every pending record dominates a partial retrieval since the remaining records would each cost at least one position eventually and can be removed from future lists. To justify concavity in h also at h=0, permit an empty wasted success, which cannot improve the value. The endpoints yield concave functions of h and their minimum is concave, starting from the affine base. Prefix sums in q and integer scaling by 2^u give O(kp³) arithmetic and O(kp²) entries, excluding large-integer bit complexity.

## Fixed-budget law

Let L₀(x)=x and L_j be j iterated base-two logarithms, used only for sufficiently large x. For each fixed j≥2 set W_j=L₁+L_{j−1}. Then

    V_j(p,0) = p W_j(p)/2 + O_j(p).

Two successes cost p log₂ p to leading order. Three reduce the coefficient by half, with a p log₂ log₂ p / 2 correction. Each further fixed success moves the correction down one logarithm. These results concern submitted positions, not elapsed time. Sol supplied an independent hazard and Jensen proof of the leading coefficients.

Lower bound. Drop the pending cost for a lower bound and use the potential φ_j(u)=u max(0,W_j(u)−C_j)/2, truncated to zero below a sufficiently large fixed domain. Choose C_j large enough to turn on above all required thresholds. The drop over s revealed statuses is at most s(W_j(u)−C_j+O_j(1))/2 when positive, by bounded u W'_j(u). The expected number revealed on width q is 2(1−2^(−q)). Induct first on j then on u. Charge every branch φ_j of the remaining unknown count. On success with q≤u/2, the smaller-budget lower bound at u−q exceeds φ_j there by at least c_j u L_{j−2}(u) for some positive constant. This follows from the quadratic base or W_{j−1}−W_j asymptotic to L_{j−2}. Thus the charge q plus the discounted extra is at least

    q + c_j u L_{j−2}(u) 2^(−q) ≥ W_j(u) − O_j(1)

by minimizing over real q. When q>u/2 the width alone suffices and the successful continuation can always use the weaker j-budget bound by monotonicity. This pays the expected potential drop. The q=0 branch uses the smaller-budget induction directly. All constants can be taken uniform at fixed j.

Upper bound. Keep the original p in the widths. With j successes left use q=ceil(W_j(p)) fresh positions, leaving pending reports for the end. If fewer remain, repeatedly query just the remaining unknowns until they are gone, then collect all outstanding healthy cells together. This tail costs O_j(log² p+p). At j=1 use the exact forced policy. At level j≥2 charge potential u q/2. Each full-width step spends q, with expected drop q(1−2^(−q)) at the old level. A success changes to the lower budget. At j=2 this adds O(p²) conditional cost, and at j≥3 the change in leading potential is O_j(p L_{j−2}(p)). Their discounted charges are O_j(1) per step. Apply the O_j(p) continuation remainder once per level change, not on every step. There are at most p+j steps and finitely many changes. This proves the upper bound even with pending records.

## Tests

Python 3.13.12. Run nice -n 15 python3.13 -B test.py and play.py. Exact unrestricted pending choices agreed with the endpoint reduction for 1134 states through p=18 and k=6. First pass 24520 states and 1216556 decisions. Explicit replay over all masks at p=4,8,12 and k=1 through 5 met the success constraints, recovered all reports and exactly reproduced the optimized expectations. Replay and planning used 350986 counted steps. At p=12,k=2 optimized, asymptotic policy and balanced blocks averaged 27.6553, 42.9690 and 34.5. At k=3 these were 20.4832, 36.4299 and 25.5. At p=96 the exact two-success planner used mean 534.1995 vs 3516 for one success. The simple asymptotic policy is a weak small-instance control. The next test is a Vepo client sharing optimal decisions across rows while paying for actual replies and fragmented requests.
Evidence manifest SHA-256 df666ffd4277105b117f648f41fc3f897fa03c300e889d03248433f75e2c3deb.
