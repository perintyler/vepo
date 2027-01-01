2026-12-19T16:37:00Z

# Independent paper challenge

Cost was paper reasoning only. Inference usage is unknown. No builds, tests, or benchmarks ran.

## Linear action selection per state

Fix a parent with \(m=u+h\) unresolved records, \(u\) unknown and \(h\) certified. For query length \(1\le l\le m\), the admissible unknown counts are
\[
L_l=\max(0,l-h)\le q\le U_l=\min(l,u).
\]
Write \(S(l,q)\) and \(F(l,q)\) for the success value and maximum failure value. Use \(F=-\infty\) if failure is impossible and \(+\infty\) for an infeasible continuation. For positive loss allowance and \(q>0\) the recurrence gives
\[
S(l,q)=V(u-q,h-l+q,d,k-1,B),
\qquad
F(l,q)=u-1+\max_{x\in[u-q,u-1]}
 \left[V(x,m-1-x,d-1,k,B-l+1)-x\right].
\]

Certifying an unknown path weakly decreases the value. Restrict a policy to assignments where the path is healthy and continue to simulate it as unknown. Deleting a certified path also weakly decreases the value. Simulate it as a healthy path with a fixed payload, omit its occurrences in real requests, and simulate any resulting empty query locally. Omitting its eventual successful occurrence saves one submission and one attempt on every branch, which offsets the unit decrease in unresolved count. The number of productive successes cannot increase.

At fixed \(l\), \(S\) weakly decreases with \(q\) because the success child exchanges an unknown for a certified path. \(F\) weakly increases because its interval expands. At fixed \(q\), increasing \(l\) also weakly decreases \(S\), by deleting a certified path, and weakly increases \(F\), by tightening the failure child's submission allowance without shifting its interval. Thus \(S\le F\) is an increasing predicate in each coordinate on admissible points. The first true point and its predecessor suffice to minimize \(\max(S,F)\) at each length, ignoring points outside the interval.

Let \(p_l\) be the first true count or the sentinel \(U_l+1\). At length 1 start the search at \(U_1+1\). At a later nonsingleton interval start at \(t=\min(U_l+1,p_{l-1}+1)\). This is at least \(L_l\) because the lower bound rises by at most one. If the previous crossing is a sentinel, the upper bound rises by at most one, so \(t\) is the new sentinel. If \(t\) and the previous crossing are real counts and the previous crossing stays admissible, increasing length and then count proves \(t\) true. If the old crossing falls below the new lower bound, raise its count by one before raising length. This intermediate point works unless the old crossing equals the old upper bound. In that case \(L_l=U_{l-1}+1\) and \(U_l\le U_{l-1}+1\), contradicting the nonsingleton assumption.

From \(t\) step left while the predecessor is admissible and true. The final position is the crossing or sentinel. Evaluate each singleton directly. There \(p_l\le L_l+1\le L_{l-1}+2\le p_{l-1}+2\). Hence across all lengths the pointer rises at most twice per length, and the total left movement is bounded by its initial position plus all right movement. The scan takes \(O(m)\) comparisons and \(O(m)\) candidate evaluations.

## All-state cost and endpoint scope

Static range maxima for rows indexed by \((m',d',k',B')\) give constant-time failure evaluation after linear preprocessing per row, for example by Cartesian trees and linear-preprocessing constant-time lowest-common-ancestor queries. Build in increasing unresolved count because both success and failure reduce it. The dense table through \(n,D,K,B_{\max}\) uses \(O(n^2(D+1)(K+1)(B_{\max}+1))\) cells including range structures and \(O(n^3(D+1)(K+1)(B_{\max}+1))\) time. The bound concerns the dense table. Sparse memoization may have different costs.

The prior one-loss-child proof covers endpoint sufficiency for parent loss allowances at most two. Higher-loss endpoint sufficiency remains unresolved in this review. The linear scan uses the entire failure interval.
