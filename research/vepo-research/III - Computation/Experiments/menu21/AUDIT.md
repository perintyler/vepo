# Audit of the shifted suffix correction

The bounded-arity schedule in IMPROVEMENT.md reaches a genuine obstacle at large menus. Its explicit per-byte correction loop and its full-correlation fallback can each take Ω(N^{5/3}) on the same family. This is a bound on those operations when executed for the large menus. The optimal cost of the coverage predicate on this family and the existence of a general Õ(N^{3/2}) algorithm remain open here.

## Assumptions

The alphabet is fixed, words are explicit, and the target is a product of letter masks. Assume exact reachability timestamps are available in Õ(N^{3/2}) total work and that each timestamp query has unit cost. Take K of order √N, allowing polylogarithmic factors. The schedule under audit isolates sites with more than K membership changes. At an isolated site, it can either enumerate the exceptional feasible starts and correct each word byte, or compute a full target-length correlation for each distinct menu excess. The family below also bounds any per-excess choice between those two operations. Work is counted on the schedule that processes all candidates.

## Family and count

Fix an integer q ≥ 2 and let M = 4q². All menus contain an empty word, so every word length is its excess. The sites occur in this order.

1. Prefix menus have excesses {0, 2^r}, one for each r from 0 through m−1. Choose the smallest m with B = 2^m−1 ≥ qM + q². Set the target length L to B. The prefix reaches every integer in [0,B].
2. There are q central sites, each with one word of each excess e in {0,1,…,q}.
3. There are q final sites, each with excesses {0,M}.

The total size N is Θ(q³). Prefix words have total length B = Θ(q³). Central words have total length q²(q+1)/2 and final words have total length qM. The target and metadata fit the same bound. Length alone determines the supports, so a fixed alphabet suffices.

At a central site with k central sites strictly to its right, the external suffix support is

    S_k = ⋃_{j=0}^q [jM, jM + kq] ∩ ℤ.

The remaining k central menus contribute all integers from 0 to kq. The final menus contribute exactly jM for j from 0 to q. Including the central site replaces S_k by S_{k+1}, adding exactly q(q+1) members. The intervals stay disjoint even at k+1 = q. Every central site therefore exceeds the threshold K for sufficiently large q and is isolated by the stated schedule.

For k ≥ 1 and 0 ≤ e ≤ q, corresponding intervals of S_k and S_k + e overlap, and intervals with distinct j remain disjoint. Their symmetric difference contains exactly 2(q+1)e integers. The incoming prefix support contains [0,B] and both suffix sets lie in [0,B]. Hence t = B−y maps the entire symmetric difference to genuine exceptional starts between the default e = 0 feasible set and the true feasible set for excess e. Reachability tests and clipping cannot reduce this count.

For each of the q−1 central sites with k ≥ 1 and each excess ⌈q/2⌉ ≤ e ≤ q, the correction loop visits 2(q+1)e² start/byte pairs, which is Θ(q³). A full target-length correlation also materializes Ω(L) = Ω(q³) coefficients for that choice. The Θ(q²) such choices therefore cost Ω(q⁵) = Ω(N^{5/3}) whichever branch the schedule uses. Counting exceptional starts alone gives only Θ(q⁴) on this subfamily. The costly step is applying those exceptions across word offsets or running the full correlation.

The supports in this construction have a simple interval description. Batched or interval-aware correction could exploit it, and the operation count does not preclude early termination, sparse output correlations or other algorithms. The open step is a worst-case batch bound for evaluating the heavy-site corrections at the word offsets under arbitrary reachable supports.

Evidence is an explicit family and symbolic count. Model inference cost is unknown.
