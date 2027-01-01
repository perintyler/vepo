# Certifying a repeated lookup schedule

A fixed sequence of lookup batches repeats between 3 and 10¹⁸ times. The first base and final disposal are free. Pay the raw bytes of each temporary target override every time it is needed, plus a nonnegative fee per file changed from the preceding base. The command returns a feasible schedule and a lower bound on the optimum without unrolling the horizon.

Run from a Vepo Slot with the pinned parser dependencies and trusted full revision IDs in old, new, target order.

```sh
python3.13 -B research/possibility/periodic.py \
  0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 \
  551a7f51a598cfb1e99f026dfd95590e8cd4e543 \
  d6a66552d3a40af452bba197cec284890bd8ccb9 \
  --fee 100000 --repeats 1000000000000 \
  --batch ino --batch cmd_lease_start --batch build_slot_env \
  --batch build_commit_message lease_debug_op \
  --batch command_kind_for lease_debug_op
```

The example describes five trillion services using fifteen stored steps. It certifies an optimum of 2,671,027,999,999,818,334 cost units, including 4,000,000,000,000 file changes. It used five cuts with 82,061 counted residual arc visits after setup. Parser discovery separately visited 1,062,718 nodes. This is a synthetic repetition of demands on historical revisions. No physical deployments, repeated transfers or executions are performed.

## Reading and checking the result

* `cost` is achievable, `lower` is a proven lower bound and `gap` is their difference. Claim optimality only for `exact` true. The best unrestricted schedule may vary throughout its middle periods.
* Each of three `recipes` contains a copy count and one period of steps. Apply each step's `newer` list against the original old projection. Apply the `overlay` list from target only for that lookup. Missing paths are deletions. Changes include junctions and the returns between consecutive middle copies.
* `receipt.path` contains three periods of integer block masks. Its two price vectors are ordered by the one-hot masks in `free_blocks`. Keep integers exact in JSON consumers. Ordinary floating-point numbers can lose both mask bits and cost units.
* In Python construct `service = Overlay(old, new, target)` as in [the single-service model](OVERLAY_MENU.md). Call `repeated(service, batches, fee, repeats)` from periodic.py. Supply the returned `receipt` as the fifth argument to repeat the four checking cuts without the proposing cut. Reconstruct using the intended trusted inputs, and read the newly computed bounds. The receipt itself authenticates neither the inputs nor any totals.

The observation is recursive Rust spelling lookup under the pinned reader, including recovery. Each stored step checks the original lexical clauses, walks the selected lookup tables and scores the file list. This gives no guarantee about Rust binding, compilation, latency or execution. The program inherits the static preparation limits of Overlay and accepts at most 128 batches per period. A cut refuses a forward arc estimate above 60,000. The cumulative flow limit is 20 million counted residual arc visits per invocation.

## Why the bounds work

Use the modular gains and sign projection of [the finite path solver](ITINERARY.md). The proposal requires a common middle period repeated m times. Multiply its gains and internal fees by m. Charge m−1 returns from its last to its first mask and both external junctions once. One maximum closure solves this restriction. Junction flows supply candidate signed prices a and b. The checker also accepts other prices within the switching bounds.

For every join, replace the negative switching penalty by price times the next mask minus price times the preceding mask, summed over bits. The price bound makes this an upper bound on gain. Set external prices to zero. Interpolate from a to b over the m middle copies, giving copy j prices at j−1 and j for j starting at one. Each period can now maximize its own internal gain plus incoming price on its first mask minus outgoing price on its last. Solve the two outside periods separately.

Each possible middle plan has affine adjusted gain in j. Their maximum is convex, so the sum of unrestricted middle optima is at most m times the mean of the first and last adjusted optima. Solve those two problems scaled by m using integers, then halve their sum. For m equal to one the two optima coincide. Round down only the final gain bound. Subtracting it from the all-old bill yields a lower bound on unrestricted cost. The direct score of the three recipes gives the other bound. The graph sizes do not grow with the repetition count. Integer bit lengths do.
