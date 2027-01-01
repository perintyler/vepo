# Reorderable import blocks at the optimal peak

For each fixed certified import order, partition its positions into contiguous blocks. Every permutation within each block must preserve the peak bound. Distinct files give exactly the product of block factorials orders in one segmentation. Results are exact maxima within the specified order and block representation. Other orders or other representations may allow more. Spelling traces only, same endpoint data as schedule115 and peel119.

|Pair or offset|Optimal block lengths|log10 orders|
|---|---|---:|
|402|25,1,1,19|42.276|
|513|31,1,1,23|56.328|
|604|52,1,1,26|94.512|
|615|46,1,1,25|82.931|
|021|119,1,1,30|229.170|
|120|4,1,11|8.981|
|144|13,1,17|24.345|
|168|1,1,16|13.321|
|192|7,1,1,13|13.497|
|216|3,1,1,1,14|11.719|
|240|2,1,23|22.714|

Between prefix masks x and z every intermediate mask in the Boolean interval is attainable. A root with old mask A and new mask B can miss somewhere iff A intersect z and B outside x contain a distinct pair of digits. Summing those indicators bounds simultaneous misses. Sol blocks121 gave two opposed arcs requiring opposite answers. The initial static solver even rejected a singleton because it combined misses at opposite boundaries. Keep singleton safety from the verified base order. After that correction the static condition still yields over a trillion orders on nine pairs. On 021 exact checking increases 116!4!30! to 119!30!, a factor of 68454.75.

For an exact test, exceeding L misses among T varying roots means hitting at most T−L−1. Restrict each all-zero or all-one endpoint reward to the interval. Charge unavoidable hits and delete impossible ones. This is a weighted partial assignment test related to [Max-SAT](https://arxiv.org/abs/1111.0040). Opposing singleton rewards cost at least their lesser weight. Check both uniform assignments and branch on one file, checking both allowed settings until a witness or proof. Worst case exponential. On 021 the exact search took 2826 states over 269 interval calls including 125 inconclusive static bounds, 1824438 charged scans and 7627 segmentation options. No timing claim.

Shrinking a safe block preserves safety. A two-pointer sweep therefore finds the last safe end for each start with fewer than twice the file count in oracle calls. A prefix DP maximizes the product over the last valid segment, summing segmentation counts on ties. All eleven winning segmentations unique. Exhaustive small interval checks agree, seed 12101. First import dependency failure and singleton failure preserved. Corrected the repeated local loader configuration.

Private d6a0cd113686d9f0a8a4b80917106d342a9be59805e291381198358e61a93241. Exact Git pins in migrate117 and history118. CPython 3.13.12, from Slot bash "$E/replay.sh" for blocks121. Stages exercised individually, wrapper syntax checked. Evidence 82920a421c7be4fdb38363f4b2bc982799c98f4988c350ef39bcf5b5f5e5c818.

Next exploit the last-file proof to characterize all tight prefix masks and count optimal schedules beyond blocks.
