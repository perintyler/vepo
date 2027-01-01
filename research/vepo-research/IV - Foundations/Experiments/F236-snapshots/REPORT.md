# Prefix sharing changes the experimental work constant

Use F234's monotone experiment family. Put n=D−1. A binary comparison g(i)≤j is the last response of F^(D−i) S F^j S for 1≤i,j≤n. The initial state and all nonterminal outputs are known. In particular the first S is a nonadmitting miss and the following F inputs cannot return a hit. We identify all values g(1),...,g(n)∈{1,...,n+1} exactly with g nondecreasing and g(n+1)=n+1 fixed.

Allow exact opaque snapshots at any input prefix. Restoring or cloning one is free, as is restarting from the root. Charge one per elementary input, including the last observation of each test. Share work across identical prefixes only. No inspection of hidden snapshot contents or equality. Only these comparison traces are permitted and an experiment ends after its final observation. This is a separate hypothetical access model, with no claim a Vepo view can currently be cloned that way. Compare the checkpointing tradeoff in [Griewank and Walther](https://doi.org/10.1145/347837.347846).

**Theorem.** The minimax action count is (3/4+o(1))n². Two simultaneously retained prefix snapshots, beyond the fresh root and a live cursor, suffice. With unrestricted snapshots three batches of comparisons suffice for the same leading constant. A completely fixed batch costs exactly 2n²+2n. Two batches suffice for n²+O(n^(3/2)). Only the leading-order unrestricted and three-batch optima and the exact one-batch optimum are claimed. Compare the larger constant at least 2.23399 when every comparison starts afresh (F235).

## Lower certificate

For even n write the table in adjacent equal pairs taking consecutive values n/2+1 through n. The first row of each pair can individually decrease by one, the second can individually increase by one. Both modifications are legal. Thus on this table a correct algorithm must test the two rows at their respective distinguishing thresholds, the value minus one and the value itself. The row-specific F chains after the first S have these lengths and cannot be shared between rows. Their sum is exactly 3n²/4. For odd n use the even construction on n−1 positions and append n+1. This is a deterministic worst-case bound which also forces these comparisons for exact strategies almost surely on the finite input set.

If comparisons are fixed in advance, every threshold in every row can be distinguished from its neighbor on some input changing no other comparison. Hence all n² tests are needed. Their prefix tree consists of n initial F edges, n first S edges, n² inner F edges and n² last S edges. Delaying repeated work can attain the union count with unrestricted snapshots.

## Which rows to visit

Use even rows as anchors, with virtual boundaries of values 1 on the left and n+1 on the right. After learning the two surrounding anchors, an odd row needs no test unless they differ. Ignore O(1) leftover boundary rows for this estimate. Suppose k interior anchor gaps have a strict increase. At most n/2+k+O(1) rows need inspection. In each such gap charge the left anchor and its intervening odd row. For the j-th strict gap from the left, both values are at most n+1−(k−j), since each later strict increase consumes at least one unit. The charged pairs are disjoint. Thus the sum of the true values of inspected rows is at most

    (n/2+k)(n+1) − k(k−1) + O(n) ≤ 3n²/4 + O(n).

Sol snap236 independently established this estimate and the paired lower instance.

## Two saved positions

Group consecutive (odd, even) pairs into blocks of at most h=ceil(√n) pairs. Handle an unpaired final odd row using the right boundary. Process blocks in increasing row order. Save the initial F prefix for the largest row index of this block. Creating these outer snapshots anew costs O(n²/h+n). Every row in this block now requires at most 2h additional outer F actions.

Learn the next even anchor by ascending threshold tests starting from the previous anchor value. Stop at the first true, or deduce n+1 after the final false. Then learn the intervening odd value by the same ascending search within the known gap, stopping before testing its upper endpoint. Skip singleton ranges. At each inner test retain a snapshot immediately before the last S and resume there to extend the inner F sequence. Thus each row costs at most its value in inner F actions. Tests per anchor or intervening row are at most one plus the gap. Gaps telescope so only O(n) final observations are needed. This uses just one outer and one inner saved prefix. The O(nh+n²/h) extra work is lower order.

## Feedback batches

With free retention, first learn every 2h-th row using all thresholds. This costs O(n²/h+n). Every remaining row now has a range between neighboring coarse anchors. The sum of range widths is at most 2hn by telescoping.

In batch two learn all other even anchors by asking all thresholds within their ranges. In batch three learn odd rows within their refined ranges. The number of final S observations is O(nh+n²/h). Each row's inner F charge is at most its value plus its original range width. Charge the visited rows by the paired estimate. Outer prefixes and first S inputs can all be shared at cost O(n). Thus three batches suffice. Querying every remaining row instead in batch two gives the claimed n² upper leading term.

## Evidence

Python 3.13 -B shared.py checks the two-snapshot strategy and the batch schedules for every monotone table through n=9. forced.py checks the distinguishing neighbors through n=2048 on powers of two and the exact sum on those inputs. At n=2048 the counted two-snapshot work was 0.77893 n² and the three-batch work 0.79188 n² on this family. Counts 264784+32736 guarded structural cases, excluding local loops. No native manipulation. Inference unknown.

Saved a8699e821bc3fe3290bf8d9b417f97e9061c3e4bcaf75d4c8e2f10af50a7feed, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest d7b042c542d2586619b7f165be542d7cd11fb9c55c4eca486f5b4478596751b8. No priority claim.

Next settle the exact two-batch leading constant or determine the price of a single persistent checkpoint.
