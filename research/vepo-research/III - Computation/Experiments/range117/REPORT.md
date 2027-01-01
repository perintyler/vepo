# Linear work per state for joint native acquisition planning

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same joint116 minimax model. Use m total unresolved with u unknown, d possible losses, k successful batches and b excess submission allowance. V(m,u,d,k,b) minimizes additional logical attempts. Fix total query length t. Write w for unknowns remaining after success. Thus max(0,u−t)≤w≤min(u,m−t). Query u−w unknowns followed by t−u+w certified paths.

For each row with d,k positive and b nonnegative, define

    S(w) = V(m−t,w,d,k−1,b)
    G(x) = V(m−1,x,d−1,k,b−t+1) − x
    F(u,w) = u−1 + max G(x) over w≤x<u.

Use zero failure charge for an empty range. The action costs max(S,F). The failure formula follows by substituting x=u−j for first failed position j. S is nondecreasing because certifying an additional unknown can only help. Simulate a strategy treating the certified path as unknown on inputs restricted to that path being healthy. F is nonincreasing in w and nondecreasing in u at fixed w. Infinite infeasible children are allowed.

For fixed t sweep u upward. Find the first w with F≤S, or stop at the upper endpoint if none. Only this w and its predecessor when feasible need evaluation. Earlier actions are priced by nonincreasing failure cost and later ones by nondecreasing success cost. The chosen crossing never decreases with u, as both endpoints move right or stay fixed and F never decreases at a fixed feasible w. Maintain the decreasing deque of G for [w,u). An insertion removes smaller or equal trailing entries, and advancing w expires obsolete front entries. A dominated entry cannot win later since its dominator is newer. To recover the predecessor add G(w−1) back just for its comparison. This uses the [sliding extrema approach](https://arxiv.org/abs/cs/0610046) with both endpoints monotone. It handles the full range without assuming an endpoint maximizes it.

One sweep over all u costs O(m) including deque maintenance and generating even infeasible rows. Repeat for m lengths and compute rows by increasing m. For sizes through n,D,K,B, positive D,K, time O(n³ D K (B+1)), retained values and actions O(n² D K (B+1)), O(n) scratch in addition. Direct enumeration of length, unknown count and first-failure position costs up to cubic per cell against linear amortized here. This dense table can do more work than sparse memoization on limited requests. Sol's independent sweep varies action length within one parent and uses static range maxima to obtain the same bound. Some math formatting in the challenge is damaged.

## Evidence

Python 3.13.12. Run python3.13 -B test.py then python3.13 -B peaks.py. The latter repeats the former. 85560 values through n=20,D=4,K=3,B=30. Each pass used 1067640 deque insertions, 1313399 crossing evaluations and 417071 predecessor evaluations. Verified every selected finite action by direct branch scan (184304 steps) and compared all states through m=8,b=10 with joint116 policy.py (76773 direct steps). All agreed. No strict interior maximum over endpoints detected. The feasible row at m=12,d=2,k=2,b=5 starts 0,0,0,2,3 then infinity. Thus the scalar one-step bound fails even before the feasibility boundary. General endpoint sufficiency remains open and unnecessary for this implementation. No native calls. Next consider sharing observations across separate revisions of a common store.
Evidence manifest SHA-256 c6e21978bc4bbdd5dfb35fc67501921749350d38179ea2ad886e3415865a65b3.
