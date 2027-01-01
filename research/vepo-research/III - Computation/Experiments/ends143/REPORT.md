# Encoding progress in the order of observations

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Private first-loss model of hazard139, all singleton outputs, fixed successful-appearance budget k and arbitrary independent fair statuses. Remove the fixed fresh prefix restriction from ties142. At any positive fresh count an optimal action exists with q≥1 fresh and either all or none of the h certified pending paths. At zero fresh count retrieve every remaining record. This construction works for any such count policy. It gives an acyclic executor with no graph compilation, preserving the exact expected position optimum when the planner is optimal. Individual failure orders can change.

## Construction

Keep the fresh set an interval [l,r]. For q=1 probe l. For q=2 probe r then l. For q≥3 probe r, r−1, then q−2 paths from the left in increasing order. Append pending if selected, largest first then the rest ascending. If only pending remain, use ascending order for one or two, largest then the rest ascending for larger lists.

After each success or first fresh failure the remaining fresh paths form an interval, since any removed prefix consists of endpoints. A nonempty pending set contains a path larger than all remaining fresh. Any failure adding pending must leave the old right endpoint in pending. A pending set of size one or two lies entirely above all remaining fresh. Indeed the first two paths that can be retained on one failure are the two largest, and with two retained there must have been at least three fresh submitted. A successful action clears all pending or leaves them unchanged. On the transition creating a pending set of size one or two its smallest element exceeds the preceding left endpoint.

Decode a rank from each list L, indexed from zero.

* For a singleton or ascending first pair use (L[0],1,0). This includes terminal pairs and positive width one.
* For a descending pair, or a descending start whose third element exceeds its first, use (L[1],0,−L[0]). These are width two. A third element is the maximum pending.
* Otherwise if L[0]=L[1]+1 use (L[2],0,−L[0]). These are larger fresh widths.
* Remaining lists are terminal of size at least three. Assign a final rank. Their largest and smallest differ by at least two.

Thus each positive call of width at least two ranks (l,0,−r), and each width one ranks (l,1,0). An unchanged l requires a strict decrease in r from a multi-position fresh call. Otherwise l advances. A terminal singleton or pair ranks strictly after its predecessor by the small pending invariant. All edges strictly increase even if a terminal list is used elsewhere during discovery. Group ready rows by identical list and pop a least-rank batch until done. Each realized list appears in exactly one call. Rank decoding uses up to three indices. A heap can schedule A row appearances with O(A log(n+1)) comparisons for n rows, apart from list formation, equality and the planner. No enumeration of potential states is needed in deployment.

This instantiates [Wong et al.'s acyclic sharing](https://chupanw.github.io/vbc/varexc-extended.pdf) by choosing semantically exchangeable query arguments to encode progress. Given fixed snapshots, row-local observations and independent untested statuses, the conditional distributions of first failing slot and planner counters are identical to the original count policy. All actual diagnosed identities must be retained for output. Expected cost equality is over the cube and does not imply pointwise equality. The rank construction is independent of the probability model. Sol independently obtained a proof through p=5 and a conditional general argument. Probing both rightmost positions first when q≥3 resolves the pair ambiguity Sol identified.

## Evidence and negative cases

Python 3.13.12. Run nice -n 15 python3.13 -B test.py and mix.py. The first sweep compared largest optimal q and minimum t on both policies through p=14 and k≤min(9,p), verifying all reachable two-end edges and ranks. 173925 expanded states, 216310 visits and 7288 planner actions. At 14 paths and k=3 the fixed order had 2322 distinct lists and cycles, two ends 2074 and no cycles. At k=6 the counts reversed to 217 and 240. Both used 16383 at k=1.

The second sweep used seed 143 shuffles of all masks for p=8,10,12. At each k=2 through 7 both policies matched exact expected positions and all budgets. 618062 row appearances, three regroupings per trace, 3438 planner actions. For p=12,k=3 the full cube cost 589 calls with two ends against 641 fixed distinct lists and 657 feasible fixed calls using separate discovery and terminal phases. In groups of eight rows the same two ends consumed 20785 calls against 16840 feasible fixed calls. The method achieves the distinct-list lower bound for the chosen policy, and can lose even to a simple two-phase executor on a different policy. No elapsed-time inference.

Next address the cost of limiting the global number of distinct labels. The k-base bound of generators138 ignores that early failures constrain the entire remaining dictionary before the first success.
Evidence manifest SHA-256 22ab1a9c66e6a6b361221518a149c62d241324136b3c87578d3be3369cf9dd3f.
