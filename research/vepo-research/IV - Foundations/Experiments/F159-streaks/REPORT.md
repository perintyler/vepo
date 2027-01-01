# Verified restarts in a sequence of saved observations

[streaks.py](streaks.py) applies F158 to an ordered, fixed tuple of immutable Vepo revision and path pairs. Job i outputs the length of the consecutive run of syntax faults ending there. A clean observation sets this value to zero. It permits the successor to restart without waiting for earlier counts. No inference about general software dependencies, semantic correctness, or historical ordering follows from this syntax label.

The implementation prices batches by F(y)=min_a(a+y2^(−a)) with final price four deadlines. Initial candidates occupy equally spaced windows. An unresolved window triggers repair over its interval and neighbors. Actual schedules rely only on verified clean observations. The budget and round cap are checked before worker evaluation. Sol streaks_check proposed a boundary fixture with exactly one intermediate reset that must be discovered by repair.

## Proof and controls

For a fixed deadline, if a tail is too long, the farthest verified reset within one deadline is at least as far as any feasible first cut. Induction gives the same dominance for each subsequent cut position when a further cut is necessary. Failure means no split using the observed resets meets the target. At full advance budget all unresolved windows and their neighbors can be read. The maximum gap between good adjacent windows including boundaries is at most the deadline. Across a failed window every intervening possible reset is exposed, so impossibility there is real. The low-budget planner is conservative and can miss useful splits.

Every segment begins at known state zero, and by induction within segments its counts equal serial counts for all stable outcomes. The separate replay binds the ordered panel and deadline, rejects oversized gaps including the tail, and checks every restart against newly fetched receipts. A false cut is rejected before job waves. No timing or statistical accuracy claim. The model is related to [parallel prefix sums](https://www.cs.cmu.edu/afs/cs.cmu.edu/project/scandal/public/papers/CMU-CS-90-190.html). An associative summary of the whole segment is a different representation that could avoid waiting for the prior count altogether. Its cost is a direct rival to optimizing the given job graph.

## Evidence

[STREAKS.md](STREAKS.md) gives the commands and example. Native replay read nine ordered files of the same revision, all clean. Two preliminary labels supported three segments in three logical job waves. Independent replay reproduced these results. Eight grouped native syntax calls over the pair of runs. The full Python suite passed 159 tests, including exhaustive six-job full-budget agreement, with 74 syntax paths clean. Configured check ran formatting only, preserving its host Cargo.lock warning. All jobs are dispatched synchronously within this research harness.

The wider holdout grid reached its work stop partway through n=7 and is retained as probe.py and first.txt. Bounded small.py completed 580 cases including larger panels up to 512 targets. Of these 289 achieved certified splits, 196 were infeasible under the reset requirement, and 95 used serial fallback despite an existing split. All counts agreed with the direct recurrence. Charge ≤6345200 structural units. Costs unknown.

Run python3.13 -B small.py and native.py here from the Slot root with PYTHONPATH set to its research/foundations. Direct suite via python3.13 -B -m unittest discover -s research/foundations -v. Parent f5923902bc16cb51ab46e6a71b7ca5cd17bac52e9c3ed06061c714289bd303fb, saved dc4d02d1284153268c2f5768305572ce478435e0832491535195fcb295d67627, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. Three guarded new paths verified by full-ID reads, explicit sync, log and disk. EVIDENCE.sha256 digest c1735fb6b2526344042018f41cf088b4149e36b7b84f88a981801ed0c19c0ec3.

Next compare reset search, compositional summaries and synchronized replay when verification cost is itself scarce.
