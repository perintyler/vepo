# Two feedback batches have a strictly positive setup penalty

Use F236's monotone response g:[n]→[n+1], threshold tests g(i)≤j and unlimited opaque prefix retention. With all probes across both batches combined, a row costs its largest threshold plus the number of distinct thresholds it uses. The remaining outer path and row starts cost at most 2n in total. Let T₂(n) be the minimum worst total to determine the table with one fixed batch followed by one batch chosen from the first answers. Then

    1889/2500 ≤ liminf T₂(n)/n² ≤ limsup T₂(n)/n² ≤ 49/54.

Thus two rounds strictly improve on the simple n² grid upper estimate while requiring more than the 3/4 leading coefficient attainable in three rounds. The precise constant remains open. This refutes both endpoint rivals in the plan. F234 relates the unweighted observation problem to [parallel merging](https://electronicsandbooks.com/edt/manual/Magazine/J/Journal%20of%20Computing%20SIAM/V21.pdf#page=43). Here the objective includes the height of the reusable prefix in each row.

## Exact adversary for a first batch

Write Q_i for row i's first thresholds and h_i for their maximum, zero when empty. On any fixed first transcript the possible monotone tables have a componentwise minimum l and maximum u. They exist by closure under pointwise minimum and maximum. For each row i every threshold j in [l_i,u_i) must be queried next. Indeed from l and u one can form tables taking l to the left of i, u to the right and either j or j+1 at i. They are legal, give the same first answers and differ only at that comparison. These tests also suffice.

Therefore the worst row cost sum for a fixed first batch is the maximum over two nondecreasing sequences 1≤l_i≤u_i≤n+1 such that [l_i,u_i) misses Q_i, of the sum of

    |Q_i| + u_i−l_i + (max(h_i,u_i−1) if l_i<u_i else h_i).

One direction uses the extrema. Conversely each candidate pair defines a feasible common transcript whose extrema can only increase this cost. This is a longest-path dynamic program with O(n³) cells using two-dimensional prefix maxima. It also gives an independent way to evaluate proposals before execution.

## Strict lower

On F236's paired hard input, the mandatory threshold in each row agrees with (n+i)/2 up to O(1), except possibly one boundary row. Thus for every first batch either it has a large height excess and already loses, or it leaves room to force high thresholds on a long prefix.

Precisely, set x=0.82 and t=0.08. Scan the first floor(xn) rows backward starting at y=n. If h_i≥y mark the row as paid and decrease y by one. Otherwise require l_i=y and u_i=y+1 in the adversary. These requirements can hold together. Between successive required rows with different thresholds fill the intermediate positions with a common single value between the two intervals. Equal thresholds have no paid position between them. Outside these positions extend with fixed extremes. Each paid row costs at least the value of y before its decrease, and each required row at least y.

If fewer than tn decreases occur then even putting them first in the scan costs at least

    (x−xt+t²/2)n² − O(n) = (947/1250)n² − O(n).

Otherwise use the paired input. At the j-th decrease the row index is at most xn−j+1 and its first height is at least n−j+1. Hence the excess beyond the paired mandatory threshold is at least (1−x)n/2−j/2−O(1). Sum the first tn decreases to get a cost of at least

    (3/4 + t(1−x)/2−t²/4)n² − O(n) = (1889/2500)n² − O(n).

This argument does not charge the first batch for the number of probes, leaving room for stronger estimates.

## A sparse diagonal construction

Take n=3m. Each block has two free rows followed by an anchor. On anchor i, for i=1,...,m, test in the first batch

    j=2m+i+3k ≤ n,   k=0,1,2,...

Also test every threshold of every floor(√m)-th anchor. These additional full rows cost O(n^(3/2)). Their presence bounds the total uncertain width Σ(u_i−l_i) by O(n^(3/2)), since adjacent known values telescope and there are only O(√m) rows between them, including the boundary intervals. Learn every remaining uncertain comparison in the second batch. All anchor row heights cost at most mn and their first comparisons cost at most m²/6+O(n^(3/2)).

For each free pair with an uncertain row, let y_i be the largest required threshold among its uncertain rows. Call the other pairs skipped. The selected y_i are nondecreasing. Two selected pairs at the same level y cannot straddle an anchor that tested y since both extrema must differ across y throughout the interval. Write b_i=2m+i. For a selected pair put

    P_i = max(0,floor((y_i−b_i)/3)).

On adjacent selected pairs this potential cannot decrease. A drop requires y_{i+1}=y_i with y_i−b_i a positive multiple of three, exactly a tested level at the intervening anchor. With r≥1 skipped pairs between selected pairs, the difference y−b drops by at most r+1 so the potential can decrease by at most ceil((r+1)/3)≤r. At the last selected pair P_i≤m−i. Thus y_i≤b_i+2+3 times the number of later skipped pairs, with the multiplication applying only to the count.

Each skipped pair j can pay the excess 3 for every earlier selected pair because b_j=2m+j≥3(j−1). Hence Σ selected y_i≤Σ b_i+O(m). Charge at most twice this amount for the free heights. Adding all terms gives

    mn + m²/6 + 2 Σ b_i + O(n^(3/2)) = (49/54)n² + O(n^(3/2)).

For arbitrary n pad upward by at most two rows and values, extending g by the largest legal original value, simulating known comparisons for free. Sol two237 proposed the simpler dense high-band design on every fifth row plus sparse complete anchors. Its 391/400 bound independently establishes a strict improvement over one. The diagonal construction uses substantially fewer paid first comparisons.

## Evidence

Run Python 3.13 -B path.py for every first mask through n=3 and direct transcript grouping. Exact worst-cost minima before outer edges are 2,7,14. The same program evaluates larger sparse examples through n=57. Lower-order terms are large there. Run gaps.py for selected-threshold sequences through six pairs in the high band and first-height lists through size five. Counts 233168+11589 guarded structural cases excluding local loops. Inference unknown. No native measurements or priority claim.

Saved a8699e821bc3fe3290bf8d9b417f97e9061c3e4bcaf75d4c8e2f10af50a7feed, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 38028f2f73b96ead1cf8618e73549e10288598afab5ef2d171ce72bf7d12ce37.

Next implement an adversarial evaluator for the work of a proposed two-wave schedule. Separate the physical cost of snapshots from action counts in any empirical transfer.
