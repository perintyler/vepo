# Most orders change under new weights, most new optima tie a stronger baseline

The fixed atomic148 optimizer proved 27 of 32 joint peak and total optima. Five-start best feasible insertion achieved the same optimum on 22 of those 27. It strictly improved on direct reuse of the original unweighted optimum in 27 of 32 comparisons. These are two new workloads on the same sixteen development graphs, with substantial shared ancestry. This tests transfer of weights, without evidence of runtime query frequency.

|Policy|Joint certificates|Insertion better than held|Certified better than held|Certified better than insertion|Lower peak than insertion|
|---|---:|---:|---:|---:|---:|
|Only names called from CLI|13/16|14/16|11|2|0|
|Capped log call weight|14/16|13/16|11|3|1|

Client means weight one if called by recognized spelling in crates/vepo-cli at either endpoint, zero otherwise. Log means one plus floor log2 of one plus the number of calls across both endpoints, capped at four. Use all parsed occurrences from sensitivity149 including recovery. Integer copies of the same endpoint masks realize weights. Same lexical groups, batch ordering and peak then sum objective. Run [insertion](https://jesussanchezoro.github.io/publications/duarte2018a.pdf) separately from forward and reverse feasible greedy and three seeded orders choosing uniformly among currently eligible groups. Every one of 160 starts stopped at an insertion local optimum. Across starts 3056191 moves and 50674841 scheduler charges. All final curves checked against weighted masks and clauses. Certificates replayed and solver witnesses checked by direct graph closure at one peak.

The forecast of at most four strict certificate wins failed. On 126 log the solver gives 143 / 950 vs 144 / 995, and on 126 client 25 / 172 vs 25 / 175. On 192 log both reach peak 190, totals 1232 vs 1244. On 174 client and 222 log the original held order already reaches the certified optimum despite all five starts losing. Combining reuse with insertion therefore leaves three strict solver wins. Sol workload155 recommended counting paired improvements even without certificates and distinguishing constructed weights from operational frequency.

Open totals are 021 and 216 under both policies and 402 client. All five peak minima are established by bounds plus a feasible witness. For 216 log, the solver interval 64–72 closes by the independent insertion order at 64. On the other four its reported intervals collapse. Full retained records include all starts and diagnostics. Next derive the missing totals and test simultaneous peak robustness across policies.

Private f69e747d4b71175e4f781082aefdd6ee54b651e73c3f05229e784a266b0d6baf, same Git controls as atomic148. CPython 3.13.12 from Slot bash "$E/replay.sh" with E pointing at workload155 and four cache arguments as combined143. Stages exercised separately and wrapper syntax checked. Evidence 436ab7956e93d7f233ba39051f2c8eb9c477694f614c7bb0ec417ef50e6a9be0.
