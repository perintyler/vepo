# The value of overlapping roles

In F255, with m=2^d action names, d+1 iid agents are optimal under common parity sampling. Now assign roles and sample independently with the same law within each role. Distinct roles may inspect overlapping features of the names. Work only with before/after histories on at least two checkpoints as in F254, given that all selected histories pass.

For any one role of g≤d agents, condition on all others. Their columns up to complement take at most 2^(d−g) values. If any bucket exceeds 2^g actions success is impossible. Otherwise normalize using one outside row. The remaining g iid draws must give every g-bit pattern on one such bucket. Thus success ≤F_g from F255. This is sharp if all other agents have distinct roles. Use one constant row, d−g assigned digits and the optimal nonzero parity law on the final g digits. A similar assignment on separate digit blocks gives a product lower bound for several groups when a constant row can be assigned separately.

## A strict counterexample to product optimality

Take 16 actions, one known constant row, and two roles of two independent draws each. Each role draws a nonzero parity mask on four public bits. A mask is a subset of bit positions, represented by an integer from 1 to 15. Success is that the four selected masks yield all sixteen distinct column patterns. Two dedicated two-bit blocks give 4/9. Sol roles256 improved this to 15/32. The first pair samples single bits, the other samples three-bit parities. Both pairs avoid repeats with probability (3/4)². After the first pair's bits are fixed, the remaining two coordinates form a random pair of columns of the second pair's incidence matrix. Its column types are 01,10,11,11, of which five of six pairs work.

Uniform policies on disjoint **mask supports**, still using overlapping name bits, do slightly better. Role A draws from {1,2,3,4,8,12}. Role B draws from the other nine nonzero masks. The success probability is 38/81, beating 15/32 by 1/2592. This is optimal in that restricted class by enumeration of 13792092 ordered uniform disjoint support choices of sizes at least two (smaller sizes never succeed), using orbits under invertible binary coordinate changes and exchange of roles.

With arbitrary B weights and uniform A on any nonzero subset the optimum is **16/33**. A can use {1,2,3,4,5,6}. B assigns probability 3/11 to 7 and 1/11 to each of 8 through 15. No claim for both laws nonuniform or for arbitrary nonlinear rows.

## Exact finite certificate

For any chosen A law let W_ij be the probability its two draws succeed together with fixed B draws i,j. Then B with probabilities p attains pᵀWp. Given candidate q let z=Wq and v=qᵀWq. Certify

    q≥0,    sum q=1,    0≤z≤v,    v>0,    zzᵀ−vW positive semidefinite.

For every p, v pᵀWp≤(pᵀz)²≤v². This proves the maximum using rational arithmetic. The matrix is related to the Hessian of a matroid basis polynomial as studied in [Murai, Nagaoka and Yazawa](https://s-murai.w.waseda.jp/papers/StrictLogconcave.pdf). The certificate checks the needed matrix inequality directly.

The 32752 supports of size ≥2 fall into 44 orbits. Starting from each unseen subset, close under adding one bit coordinate to another. These transformations generate all invertible coordinate changes by elementary elimination. They permute the complete list of parity masks preserving success. The enumeration visits every subset and checks the total in each size class. For each representative complete.py finds a candidate face by 800 numerical updates, then solves for a rational stationary vector using a minimum-norm solution on the face and checks the certificate. The heuristics influence only which witness is proposed. Failure to certify any case invalidates an upper bound based on this search. All 44 passed. Only one A orbit achieves the largest value. verify.py recomputes all 840 successful unordered quadruples among 1365 from the actual induced columns and checks all 44 rational inequalities using another pivot order.

## Record

Python 3.13 -B from this directory. search.py → first.txt. response.py → second.txt left 18 singular cases unresolved. revised.py → third.txt hit an active-set cycle, retained. complete.py → fourth.txt fixed both. emit.py → solutions.txt then verify.py → check.txt. Guarded 44537 first cases, 32920 initial response, failed repair charged at most 33000, two traversals with 32796 cases and 35200 numerical updates each plus ≤12000 direct verification cases. Conservative aggregate ≤258449 excluding inner arithmetic. Inference unknown. Saved 4504f4f78106c2d1a4d98053e04aa7df3c3ca12eabd6b8de003028637c97d77c, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest d7b1ef4b4b7800c47644a8ba131e02612c92ea4570b065e3f6943491d96eae64.

Next implement positive connectivity certificates with explicit compatible countermodels and a guaranteed path on actual endpoints. Evaluate the coordinated and independent history generators under that checker.

