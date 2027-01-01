# Paid lanes in a batched saved-revision guard observer

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same immutable panel, stationary snapshots, installed 2bb27f6, refresh197 checked observer, per-pin and recipe restrictions as schedule201. The observer now receives all surviving packets for a batch together before any result installs. Each packet executes serially inside the command. This implements the synchronous information constraint without measuring parallel speed. Every duplicate is paid and its issue checked before skipping redundant compilation.

## Finite design

Fix N=64 and a uniformly permuted prefix of 26 labels. B=1. At width d following j previous marks, expected paid probes to a size-s serviceable class equal

    d choose(N−1−j,s−1) / choose(N,s).

Place one member in one of the d positions and all s−1 others outside that position and the j previous positions. Sum over batches and add s choose(N−26,s)/choose(N,s) for misses. Unsupported ratio 1+26/64. This linearity identity is a Lean candidate. [Agarwal, Assadi and Khanna](https://arxiv.org/pdf/1810.13351) study within-round permutation policies with stopping. Here fixed simultaneous blocks pay for every duplicate and a failed probe leaves a mandatory native demand.

Enumerate all 12650 ordered positive five-width schedules, comparing integer numerators over 64!. Unique classwise minimizer (1,3,6,8,8), binding size three, maximum 1.49155146. Sol independently derived the formula and flagged that classwise dominance need not be exact aggregate minimax if 3 cannot tile 64. One batch scores 26, flat (6,5,5,5,5) scores 6, geometric (1,2,4,8,11) scores 1.51014045, sequential 1.40625. On the already known schedule201 matrix the predicted mean total among 64 anchors is 35.2154, 19.9017, 17.7752, 16.9742 respectively, with classwise optimum 17.9766. A different criterion can change the winner.

## Live results for seed 205

| schedule | surviving widths | duplicates | monitored parses | native parses | total | monitor duplex bytes |
|---|---|---:|---:|---:|---:|---:|
| edited first | – |0|0|66|66|0|
| native memo | – |0|0|66|66|0|
| one per public bin |5|0|5|14|19|22956|
| one batch |26|17|26|11|37|141552|
| flat |6,1,3,1,0|2|11|11|22|51459|
| geometric |1,2,1,3,2|0|9|11|20|39120|
| classwise optimum |1,3,1,4,0|0|9|11|20|39120|
| sequential |nine singles|0|9|11|20|39120|

Each nonempty width used one monitor invocation. Every marked-prefix policy encountered two refusals, stored eight native fallbacks and compiled 1799 transitions, with 430 projections including 158 issues. Monitor visits fell from 8644 for one batch to 4571 for the last three. Edited first remains wire winner at 339963 syntax duplex bytes vs 359026 for prefix schedules, 360017 for bin and 378667 for memo. Registration 33808 saved value bytes and each monitor indexed 7960 source bytes with 936 menu bytes. Count setup and validation separately. The bin heuristic selects the first member per length and LF mask. Only the guard authorizes coverage. This particular panel makes that heuristic strong. Two equal large hidden classes in one bin would force native service on half the bin.

Every arm matched four cold and warm orders across 11 snapshots and 2860 destinations each. Independent audit reconstructed exact batches from the prior matrix, checked all packet traces against 26 separate fresh observer calls byte for byte, and validated current pin evidence before cache hits. The private run paid 578 Vepo launches, 264 syntax requests, 16238 positions, 1516 cold control parses, 30 withdrawals restored, two table dumps and 69 monitored parses before the single-packet audit. No timing claim.

Python 3.13.12. Use schedule201 dependencies. Run opt.py all > opt-all.txt and ties.py all. Run run.py "$T/new" "$(which vepo)" "$T/b3-bind61.dylib" "$OUT/payload1.json.gz" "$T/refresh197-2" then audit.py 1 "$T/refresh197-2" with adjacent outputs and prior schedule201 evidence. Next exploit the first concrete scanner disagreement to split uncovered bins.
Evidence manifest SHA-256 cb1d6c5ff68bdf2ee3d5c2d02291d0b267bde2d01bba4edbdd42cfbc0ba25f88.
