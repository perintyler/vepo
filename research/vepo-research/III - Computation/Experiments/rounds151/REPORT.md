# The exact round law for shared path graphs

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. As in diamonds150, every word in a product of h finite alphabets is a demanded path. It tests one gate per level, in order, with one common unknown terminal. A singleton reply identifies the first failed gate and its payload or the terminal. Fixed epoch, arbitrary gate masks. In each round commit a set of names before seeing any of that round's replies. Count names, including unsuccessful ones. The unique-live-path hard case gives known-order prefix feedback related to [Afshani et al.'s hidden-order Mastermind model](https://arxiv.org/abs/1812.08480). Here the order is known, many or no gates may pass at a level, and all reports must be acquired with bounded rounds.

## Exact partition formula

Make an ordered string with m_i−1 copies of level i for each arity m_i, then one terminal symbol. Partition into at most r nonempty consecutive segments. A segment with runs of lengths d₁,…,d_k costs

    d_k ∏_{j<k} (d_j+1).

The minimum sum of segment costs is the exact deterministic worst case. For binary choices each segment of length d costs 2^(d−1). Take min(r,h+1) segments with lengths as equal as possible, by splitting and discrete convexity. The general optimum uses O(rN²) arithmetic on N symbols and O(rN) values, ignoring integer bit lengths. Sol independently proved the binary formula and supplied a count-state recursion for other arities.

### Adversary

Leave exactly one passing alternative per level, withholding the live prefix. In a batch of q consistent probes, if the first remaining level has m alternatives and q≥m, choose a least-used alternative as live. Retain at most floor(q/m) probes. Consume the remaining m−1 symbols of that level and continue in the same round. If 0<q<m, rule out q alternatives including all probed options, leaving a live choice among the others. Consume q symbols there and end the round. This can grant extra information to the solver. Forced singleton levels cost no symbols. A terminal symbol requires at least one surviving probe. Discard probes inconsistent with previous revelations. Multiplying the integer costs back through the completed levels shows that consumed symbols form a segment costing at most the batch size. For example, when q=m−1 the last untested choice is forced, but the batch cannot enter the next level. An unseen terminal remains ambiguous. The segments must therefore exhaust the string. Zero-progress rounds can be omitted.

### Construction

Maintain a prefix with known passing representatives. If untested alternatives remain there, each can be resolved next round with one query, using the known preceding representatives. Call these repairs. An entirely blocked level cuts off the suffix. In the remaining suffix the first level may already have lost alternatives. All deeper levels are fresh. Recompute its string from the remaining choices. A level with just one possible choice needs no symbol since every probe extending past it will test that choice.

Send the product of all viable alternatives at levels before the last run of the next optimal segment, then d_k distinct choices at its last level, filling in one fixed suffix. Include all waiting repairs independently. If the segment ends at the terminal this exercises every reachable choice. If a level is fully blocked earlier or a forced choice fails then nothing further downstream is required. Otherwise all levels before the last run have been resolved. If none of the d_k choices passes, exactly that run has been removed from the remaining level, as planned.

If at least one passes, let t be the number of untested alternatives at that level. They become t repairs. This removes the t−1 residual symbols of that level, and the common suffix was probed at least once. Each additional passed suffix level of arity b adds b−1 repairs and removes b−1 symbols. The final suffix failure removes one more symbol, or makes the rest irrelevant if forced. Reaching the terminal also removes one symbol. Thus compared with the planned residual string, at least one extra symbol disappears per new repair. Removing a leading symbol saves at least one unit from any partition, including when it empties the first segment. This pays all repairs in the next round while preserving the round limit. A last round necessarily extends to the terminal if still required. Extra observations from repairs may be ignored. This yields a constructive upper bound even with simultaneous successes.

## Evidence

Python 3.13.12. Run nice -n 15 python3.13 -B test.py for all masks on seven mixed arity profiles and all relevant round counts. 568160 logical submissions, matching the formula at the maximum for every case including (3,2,4), (4,4,2), (1,2,1,3,1) and six binary levels. brute.py independently minimizes over every relevant batch from posterior outcome sets on five smaller profiles (797 states, 71478 charged partitions). All agree. The partition law and first-symbol savings are Lean candidates.

Two live private Vepo fixtures from diamonds150, installed 2bb27f6 binary b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6. Saved pins 7ff0bd0a756a557981b96ad29ad64085676957f6620b519f9e0846eae57a55ed and 65bac8d27a01d00b185fc1eaeef04b8cfa0f7bcc5aa5d9b4a0d37bf2424e5664 over commit 836d66b2371091cf1c1821b4ae1b73df316019a5. Per fixture 101 stable snapshots, each with 64 singleton and both full orders. All reports matched across every policy and rotating cold controls. Complete traces agreed after verified pin renaming. Every batch was built before issuing its members, executed serially for verification. No concurrent timing claim.

| rounds | peak | total queries | sent | received |
|---|---:|---:|---:|---:|
|1|64|6464|723968|2410900|
|2|12|948|106176|355534|
|3|8|679|76048|255632|
|4|7|657|73584|247492|
|6|7|654|73248|246382|
|adaptive diamonds150|7|555|62160|208357|

Each warm client parsed once. The new scheduler minimizes peak calls, and its mean can lose to an adaptive alternative. Materialized canonical outputs remained 2269524 bytes. Planning counters labelled consider in raw logs belong to the old adaptive method only. Each run used 175 launches, 16724 requests, 29576 positions and 192 verified withdrawals and restorations. Run python3.13 -B run.py "$OUT/new" "$(which vepo)" "$L" "$OUT/payload1.json" with bind61 helper L in two independent private roots. Then run verify.py payload1.json payload2.json next to test1.txt and test2.txt. Next examine compressed output and independent demand after acquisition.
Evidence manifest SHA-256 16f48a2db6ddb5752f650b51fadca47c7aa8908f75517c400a0367ae3483c5de.
