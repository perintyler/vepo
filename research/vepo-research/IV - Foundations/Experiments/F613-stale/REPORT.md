# Shared errors can be informative

Saved 3c56c1d4c66826263092a691c8ba364d1fdc89bf4af550ee202db82ff67d7fd5, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 1d0987cc5f1f500e6edcb67e768ef973b7f1c0bc455ee8be8f4fb058b99552f5.

Verify F604 and its F574 inputs. Take the 15 presence histories on 11 saved IDs listed in offline.py. For every ordered pair of distinct snapshots replace the observation vector of the first by the second in memory. These are synthetic stale reads. No native failure was induced or observed. Keep an untouched control. Build F612 for all location pairs with unit demands (five comparisons) and maximal matching demands (nine). Each comparison returns 15 flags.

For each path p and potentially faulty endpoint v, let S(p,v) be the set of transitions consistent with every comparison not touching v. Local diagnosis takes the union over v. Joint diagnosis first removes each v for which some path has an empty set. This is exact under at most one arbitrary shared faulty vertex, since any per-path choices with the same surviving v can be realized simultaneously. The model allows arbitrary incident errors and places no additional constraints on introduction batches. It can be more pessimistic than the particular stale-copy mechanism. [Multiprocessor diagnosis](https://rtcl.eecs.umich.edu/rtclweb/assets/publications/1994/lee1994probabilistic.pdf) likewise studies fault explanations from shared graph observations. Here the unknowns also include the true software transitions.

| Panel | Replacement | Cases | Exact path locations separately | Jointly | Unique support cases |
|---|---|---:|---:|---:|---:|
| 5 | adjacent |20|0/300|0/300|0|
| 5 | farther |90|95/1350|679/1350|0|
| 9 | adjacent |20|0/300|21/300|0|
| 9 | farther |90|302/1350|1037/1350|44|

All truth retained. On the robust panel every distant case improved some set, and no local pair with required separation three or more remained together. Even without changing any label, allowing for one potential failure left zero exact locations on either panel. A diagnostic anomaly can make some actions more certain by localizing the failure. Counts enumerate this translation only, with no sampling interpretation.

Sol's limit holds with even stronger observations. Starting empty, add a then b then cd, but copy snapshot 2 over snapshot 1. Alternatively add ab then c then d and copy snapshot 1 over 2. Both report empty, ab, ab, abcd with clean extreme snapshots, every true transition occupied and all pairwise observations identical. Even with known faulty position in the first case a and b could have arrived in reverse order.

Python3.13.12 -B -P offline.py with research/foundations on PYTHONPATH. 748244 inclusive units. Inference unknown. Next ask what verification complexity emerges when multiple faulty endpoints must be explained jointly.
