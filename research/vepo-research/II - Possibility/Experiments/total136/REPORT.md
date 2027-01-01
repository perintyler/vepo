# Exact lexicographic migration costs on eleven revision pairs

Each permutation imports each differing Rust file under crates once, using empty for absence. A root observes per-file bags of complete function bytes through transitive matching of recognized call spellings, with duplicates, absences and parser recovery. Only two endpoint caches are present throughout. A miss means neither cache matches that observation. Minimize the largest miss count across prefixes, then the sum at that peak. This permits invalid intermediate sources and gives no execution, binding, compilation or time guarantee.

|Pair|Files|Peak|Repeated insertion total|Certified minimum total|Largest block|
|---|---:|---:|---:|---:|---:|
|402|46|1326|27733|27733|4|
|513|56|1142|24630|24630|5|
|604|80|1259|39138|39138|9|
|615|73|1155|33302|33302|9|
|021|151|2317|161967|161967|14|
|120|16|574|1903|1903|3|
|144|31|422|3242|3211|7|
|168|18|206|493|493|5|
|192|22|73|504|495|6|
|216|20|27|242|242|10|
|240|26|73|581|570|11|

The earlier histories informed method development. These are finite comparisons with area131's repeated best insertion to convergence from the same certified peak plans. The main gain on development pairs is certification. Direct improvements are confined to three histories.

## Proof

Adaptive deterministic replay makes an old cache hit equivalent to avoiding its old read set A, and a new hit equivalent to containing its new read set B. Varying roots have intersecting masks by first differing read. Their miss cost f summed over roots is submodular. The cumulative objective includes minimum linear arrangement when the two masks coincide on graph edges.

Immediately before completing the certified core all its files except one are imported. Count directly forced misses and disjoint pairs forcing one miss regardless of a bridge digit. Verified migrate117 and peel119 plans attain the lower bound across possible last digits. At equality uncharged roots must hit, giving implications from old to new read sets. In each charged pair the bridge forces one miss in either orientation, so the other root must hit. Propagate these implications to get tight122's mandatory and optional sets. Every surviving region is a full subcube here. A label with zero singleton and zero complementary singleton cost has all marginals zero by submodularity. If optional, put it first without increasing total or peak as Sol total136 proved.

For each remaining boundary, minimize the sum on the predecessor side and the reversed complementary suffix independently without a peak constraint, swapping endpoint masks for the latter. Sum and minimize over boundaries for a lower bound. On five large pairs separate the most frequent projected old support C. All C digits are mandatory. With O all other possible predecessors, let z be the largest marginal of any one outsider in any singleton C context. Moving an outsider b left across the first r core digits T changes the sum by at most r z minus f(O union T) plus f(O). Indeed, comparing prefixes ending at those r core digits adds r marginals of b, each bounded by z. Subtract the marginal of T in the initial outside context including b, at least its marginal after O. This is the shifted telescoping test of separate135. Remove the constant activation of C at nonempty sets in the projected function. Its residual is submodular. Checking the linear inequality at principal chain knots suffices by interpolation. Every test passed, so moving all outsiders first is lossless for the relaxed problem.

For each segment subtract its fixed starting cost, and strip full-support old and new terms that contribute fixed totals. Compute a [Sidney-style decomposition](https://arxiv.org/abs/1607.07598) by minimizing the submodular cost minus the endpoint chord by a cut. Split strictly below the chord recursively. Stable partition at such a minimizer cannot increase total. Each inversion contributes opposite slope terms by submodularity and minimality (area131). Thus the optimal total is attained with these segments in order. Solve each remaining block by subset DP and recompute the full order in the original function. Sol stressed that separate total minima could violate the peak. Here all eleven best witnesses attain both the relaxed lower bound and the required peak.

## Checks and scope

The 151! possible orders reduced to 32 boundary choices after removing three neutral optional digits. The computation used 14746747 flow arc scans, 578048 total local table states, 11660160 transform and DP updates and 5246000 charged support probes. Different primitives exclude interpreter work. No inference of runtime savings by dividing factorials by counters. The proof can fail on large irreducible blocks, loose core bounds or incompatible peaks.

58 tiny certified subcube cases agreed with 43162 enumerated permutations (13601). All original witnesses independently checked on endpoint masks at every prefix. Concrete graph replay agreed at every prefix on ten pairs. On 021 that pass hit the eight-million-visit guard. A subsequent pass checked every fifth prefix and an attained peak directly in 3703414 visits. No full concrete check claimed on 021.

Private cdfa4edd1ee8c94cce8c69b2a26990f98805c1b24fa6a9b64a47c9fa0f59a55d on d6036f206787580a4b0f6d8548b43e1579589ecf. Pinned development pairs below and history118 offsets 120,144,168,192,216,240 to each minus 16 along first parents of this base. CPython 3.13.12, from Slot bash "$E/replay.sh" for total136 using frozen prior graph inputs. Stages exercised separately and wrapper syntax checked. Evidence 8e150488a2cf62d6dacf4553380628c17cf467a6e296671e15f16d9855dc40c1.

    021 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b d6036f206787580a4b0f6d8548b43e1579589ecf
    604 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
    513 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    615 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    402 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b

Next seek a smaller certificate directly checkable from the order and block masks without replaying any flow optimization.
