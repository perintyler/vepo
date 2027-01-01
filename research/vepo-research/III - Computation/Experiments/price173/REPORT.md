# A measured-in-positions price for a shared call

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same 4096 equally weighted masks of two independent six-row groups, cap six shared path symbols, exact all-input gate and class evidence. Cost is positions plus r times nonempty requests. Break ties by positions then calls. r is a hypothetical input, with no estimate of machine time. Extends the [homogeneous state aggregation](https://cdn.aaai.org/AAAI/1997/AAAI97-017.pdf) implementation in pooled172 with a pooled call charge that couples the groups even for a fixed word.

## Exact search

Keep the full Cartesian action product. Within one symbol give each group half of the call charge for acting. The sum paid locally never exceeds the true charge. Each local controller can simulate the other group's independent remaining bits and imitate the joint trace. Thus minima for the local problems add to a lower bound after scaling by the other group's number of completions. Use this bound also for each candidate action. Add the missing half charge immediately when exactly one group acts. As joint child values are computed, replace their respective local bounds by the exact values with product multiplicities. Each adjustment is nonnegative so a candidate reaching the incumbent can be pruned. Consider all fixed words starting with x by symmetry, pruning by their split bound.

For reduced r=a/b and X=2^34 charge 2(bX+32768) per repeat and 2(aX+1) per joint call. The latter also splits integrally. This encodes the stated priorities since total calls ≤24576 and repeats ≤32768 across all complete inputs, and the two low-order tie terms together stay below 2X. Fresh positions are constant. Sol proved that complementary prices depending on symbol and round can strengthen this bound. For two groups requiring different paths with no fresh gates, charging each path fully to its respective group certifies both calls, where a constant split only certifies one. This improvement was not needed in the implementation.

## Exact observations

| r | adaptive positions | adaptive calls | fixed positions | fixed calls |
|---|---:|---:|---:|---:|
|0|54450|21128|54528|17125|
|1/64|54466|19787|54528|17125|
|31/1331|54466|19787|54528|17125|
|1/32, 1/16, 1/4|54528|17125|54528|17125|
|1/2|54904|16121|54904|16121|
|1|57344|12734|57344|12734|

The minimizing fixed word returned was xyxyxy except at one where it was xxxyxy. At 1/64 the intermediate policy improves over the minimum-position adaptive endpoint by 317/64 positions in total score and over fixed by 1306/64. At 31/1331 its 62-position saving exactly pays for the 2662 extra calls. Since every policy's score is affine, optimality at two endpoints implies optimality throughout the interval for the same cost pair. The fixed pair (54528,17125) is optimal among all adaptive policies on [31/1331,1/4], including a score tie at the left endpoint. The adaptive pair (54466,19787) is optimal on [1/64,31/1331]. The best adaptive score is strictly lower than the best fixed score on [0,31/1331), since that adaptive pair alone beats the fixed line there, and the fixed pair is fixed-optimal throughout by the same interpolation. This leaves larger prices beyond 1/4 unresolved between samples.

## Replay

Run python3.13 -B priced.py with each of 0, 1_64, 31_1331, 1_32, 1_16, 1_4, 1_2 and 1 separately in a private copy. Python 3.13.12. All returned policies were physically reindexed and replayed on all 4096 inputs with explicit gate and class checks, 49152 group-pair round iterations per price. Zero reproduces pooled172. Largest observed search at price one included 2101876 joint child combinations and 117650 joint states. Two earlier attempts at 1_64 failed before reporting values. price.py reused a permutation name for a weight and score.py omitted division by two in the tie decoder. Both failures are preserved. Ten serial passes total. No native execution. Next compare the compiled policies on the native transport against simpler batching and test whether price gains survive the setup and wire costs.
Evidence manifest SHA-256 ea4cf5316b610a7a09f6ebc140827e61724e755b08d6f1f3c06bd3c295c46205.
