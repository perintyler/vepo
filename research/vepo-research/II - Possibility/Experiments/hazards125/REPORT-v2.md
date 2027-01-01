2026-12-19 16:03:36.232468+00:00 • Correction of transcription of 604, counts imported from second.log. Supersedes REPORT.md.

# Crossing events recover three more counts

Under the endpoint spelling objective and certified optimal peaks of migrate117, the complete optimal permutation counts are

|Pair|Orders|Feasible marked words incl empty|Weighted table entries|
|---|---:|---:|---:|
|513|73174944598989329085039477878892304311170214395904000000000|36|137504|
|604|1874308354770133069711329953036373740967180325977263613118776133066554940827107328000000000000000000|16|26682|
|615|3171552929659522384220286910771201054856043221778207828942389578189032652800000000000000|12|12122|

Start at the largest tight pre-transition mask X and walk backwards deleting files. At state S each miss indicator equals one minus the rewards for avoiding all old reads or containing all new reads. The rewards are mutually exclusive and supermodular. Hence further deletions can only decrease the marginal cost of deleting j. Only H, the digits with positive initial increment, can cross from cost ≤ L to cost > L. Sol hazards125 proved at most min(|H|, floor(|X|/2)) upcrossings and gave sharp disjoint pairs. Checked one to four pairs. The real maxima of 5,4,3 disprove our small crossing prediction even on these revisions.

For j in H compile good(S+j) AND bad(S) as a Boolean diagram on other digits. A marked word is an ordered subsequence of upcrossings, allowing unmarked crossings. Start from any subset of X and extend a feasible word by taking any subset of a possible last post-state as the next pre-state, requiring j present, crossing and clearing it. Any such gap can be filled in arbitrary order. Downward closure at each diagram test keeps the high child closure for value one, and the union of both closures for zero. Compare [Schachte and Søndergaard on closure operators](https://doi.org/10.1007/11609773_1) and [knowledge compilation](https://arxiv.org/abs/1106.1819). Our synthesis uses this operation to filter marked words before weighted counting.

For a word of length r fix the other marked bits at each event using their relative order. Process remaining labels in diagram order. Assign each to one of r+1 gaps. A digit in gap j, numbered from zero, is present at exactly the first j checkpoints. Carry tuples of residual diagrams with a sparse table indexed by gap sizes. Multiply each satisfying assignment by the product of gap factorials. Globally irrelevant digits lift by the quotient of factorials. Summing these masses with sign (−1)^r counts a path with t upcrossings exactly (1−1)^t times, selecting just legal paths. For all three pairs the free boundary bits are irrelevant by diagram support. Sum by their counts, lifting the mandatory prefix and multiplying by the unrestricted suffix factorial as certified in tight122. All word counts checked against 48 seeded all-permutation oracles. Compare diagram124 which capped at 500001 cofactors on each. No assertion of runtime gain.

021 remains open. Event construction exceeded 200000 nodes. Computing the two cofactors jointly succeeded in 151358 total nodes with original variable order, so we retained that order. Closure exceeded the cap during the second word. Only 110 digits affect legality, all mandatory. The last possible bad state has 25 deletions on that support. Next use the total 16 positive units to remove interactions that cannot fit into any bad state, then exploit equivalent file classes.

Private d6a0cd113686d9f0a8a4b80917106d342a9be59805e291381198358e61a93241, same frozen graph inputs as diagram124, pins in migrate117. CPython 3.13.12. Run bash "$E/replay.sh" from Slot for hazards125. Stages exercised separately, wrapper syntax checked. Evidence 8dc0c762e3b27538eab5dbfc046f6be20c7c20b068a53c92779e51ba200af383.
