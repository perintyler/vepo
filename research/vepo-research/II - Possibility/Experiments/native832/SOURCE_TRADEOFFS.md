# Search source edits at a fixed physical distance

Use the [spectrum prerequisites](SOURCE_SPECTRUM.md) and run from the Slot root.

```sh
python3.13 -B research/possibility/source_tradeoffs.py --distance 426 --max-edits 425
python3.13 -B research/possibility/source_tradeoffs.py --model research/possibility/tradeoff_example.json --distance 409 --max-edits 411
python3.13 -B -m unittest discover -s research/possibility -p test_edit_frontier.py
```

An edit is a set of changed labelled occurrences. Its distance is the **minimum** number of physical switch flips between admissible old and new realizations. The requested distance must match that minimum exactly. Minimize both the number of changed occurrences and the sum of their labelled bytes. Overlapping occurrences can charge the same physical bytes. Paths and physical witnesses are separate measurements.

The JSON frontier lists every nondominated pair, its exact number of distinct visible edits and whether a positive linear price can select it, including ties. Without an edit cap the selection minimizes changes, breaking ties by bytes. With a cap the selection minimizes bytes among qualifying edits, breaking ties by fewer changes. The selected pair's count excludes edits with equal bytes and more changes. In the second example, 411 changes cost 32582 labelled bytes with 36 ties. Its neighbors at 410 and 412 cost 32703 and 32458. The midpoint costs 32580.5, so every positive linear price misses this efficient point.

Only the selected witness is materialized. The output includes zero-based occurrence indices in `xor`, the physical realization, changed paths and source audit. The verifier checks the pinned physical distance, reconstructs files and reparses the source. Build and runtime behavior remain unverified. Empty distance layers, infeasible input constraints and an insufficient edit cap have distinct statuses. A resource limit returns `unknown`.

## How completeness is checked

1. Compile the same deterministic projection as [signed scoring](SOURCE_SCORE.md) without evaluating population coefficients. Each visible edit has a unique derivation with degree equal to its minimum physical distance. Product children have disjoint choices. Convert complemented occurrences to a constant plus a negative increment.
2. For integer score S = P edits + Q bytes, P ≥ 0 and Q > 0, relax target degree d by minimizing S + λ(d − degree). The resulting value is a lower bound at d. Each minimizing derivation also gives a line bounding this concave function from above. Bracket with opposite slopes and probe their intersection, checking both neighboring integers for termination. After 16 probes switch to bisection. This specializes [Kelley's cutting planes](https://epubs.siam.org/doi/10.1137/0108053).
3. At an inclusive score cap pass the excess over the lower bound down the circuit. Product excesses add and each is nonnegative. A branch consumes its gap above the parent minimum. Share the largest incoming allowance. Within a fixed degree, a dominated partial edit could be replaced in any completion. Keep the [Pareto sums](https://arxiv.org/abs/2409.10232), adding equal-pair counts at disjoint alternatives and multiplying across independent choices. This retains every globally efficient edit under the cap with its exact multiplicity.
4. Find both endpoints by growing the cap to the first nonempty result. Use a change premium greater than the entire bill range for the first endpoint, then pure bytes for the other. Between consecutive known points (x,y) and (u,v), with x < u, choose P/Q = (y−v)/(u−x). Probe near the lower bound and split at any interior results. On a miss, search through the closed chord score. If that also misses, use P(u−1)+Q(y−1), which covers the entire strict integer interior. A unit gap in either objective needs no search. Overlapping queries never add their counts together.

The 128-byte probe margin affects work only. A broad gap can require large intermediate frontiers and compilation can be exponential. Counters report scalar node visits, candidate products, degree pairs, ordering charges and retained rows separately. Limits include two million cumulative intermediate table keys, two million retained rows of each kind, 5000 price probes, bounded integer counts and periodic memory checks. A large represented population alone implies no speedup.
