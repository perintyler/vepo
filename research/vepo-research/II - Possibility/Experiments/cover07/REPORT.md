# When do nearby queries determine every isolated result?

## Claim and observation contract

On a known template of explicit line blocks controlled by n possibly repeated bits, let an experiment reveal the vector of unknown Boolean labels of the exact (requested rank, line bytes) keys present on one mask. The label function is arbitrary but fixed and fully determined by the key. Missing ranks are known U. All input bytes, line boundaries and rank projections are available. We seek the vectors at all n masks of weight n−1, using experiments of weight ≤r. This changes the released Foundations scalar model. It permits stable observations to be shared solely on complete input identity as in Computation.

The exact deterministic adaptive call count equals the minimum cover of the target keys by legal masks, or infinity when impossible. If any transcript leaves a target key unseen, changing only its label leaves the transcript unchanged and changes the answer. Every feasible leaf therefore covers all keys. Conversely any cover works as a fixed query list. Additional dependencies, environment changes and transient read failures invalidate the reuse step. The failure control gives two equal first lines but a hidden second line changes the answer. A failed independent acquisition must be retained. The theorem says nothing about prediction of labels that are not observed.

For one tested rank each mask provides at most one key. The optimum is simply the number of distinct present target keys if each is attainable. For every candidate supplier variant fix its bit including every earlier occurrence, and accumulate prefix length by distinct bit as in rank02. Retain a minimum-weight mask for each length smaller than the rank, breaking ties numerically. A valid supplier offset now gives the least radius for that key by minimizing across suppliers. With t blocks, E explicit line entries, R=min(rank,E+1), this takes O(tnR) arithmetic steps and O(tn+R) cells after target discovery. The largest minimum over target keys is the sharp feasibility radius. Target discovery here directly scans n explicit compositions.

For multiple ranks, derive d independent prefix length differences for candidate suppliers as in suite04. Enumerate Z reachable shifts with one representative per shift. At a fixed shift each bit value grants a known subset of the K target keys. Run the shift DP again, accumulating their union and keeping the least (weight, mask) per state. Retain only the prescribed final shift. All grant predictions used on such paths are exact, since all relevant start offsets agree. At most Z times 2^K states per layer and O(n Z² 2^K (d+1)) tuple and arithmetic work suffice after computing grants (O(Zt(n+Q)) for Q ranks). The reference saturates neither counts nor masks. Solve set cover by branching on a required key and memoizing the uncovered subset. With M profiles this adds O(M 2^K) candidate checks with polynomial witness handling. This is standard exponential set-cover DP, compare [Nederlof](https://arxiv.org/pdf/1608.03439). Projection and minimum-radius discovery are charged separately.

## A sharp change at a vector output

Even with r=1, two line symbols, no missing ranks and a single length dimension, deciding if a given number of calls suffice is NP-complete. This concerns the minimum number of experiments across many outputs. A fixed suite can still be verified by the polynomial method of suite04.

A fresh independent Sol reviewer supplied the following reduction. Given m≥3 sets over k elements, use m bits. Prefix block i emits one zero or 1+d_i zeros with d_i=m+i−1, indexed from one. Let D sum the shifts. Append k(D+1) fixed binary lines. Query rank m+j(D+1) for element j=1..k. A mask of shift s reads tail position j(D+1)−s. Different elements use disjoint intervals. Put one at every position for each target shift D−d_i. At singleton shift d_i put one exactly when set i contains j. Set all other entries zero. The minimum target shift exceeds every singleton shift. The empty mask observes none of the target keys and each singleton covers exactly its set. The tail is polynomial length and all ranks exist. The m+1 legal queries and m targets can be explicitly checked in polynomial time. The reduction is exact even when the sets cover all elements. Our three-set example has optimum two versus three greedy selections.

## Results

35 small instances, 16,872 mask evaluations, 155 radius checks. Direct enumeration matched every nonempty minimum-cost profile and breadth-first union search matched every optimum, including 35 infeasible cases. The 96-bit rare key requires radius 95. The alternating two-symbol tail produces the same target symbol for every weight-95 mask and requires radius one. Both need a single call once feasible. This is a concrete limit of using degree as the only measure of difficulty.

| Real ranks | Target keys | Minimum radius | Minimum calls there | Profile transitions |
|---|---:|---:|---:|---:|
|231|3|2|3|1204|
|408|8|4|8|408|
|482|3|4|3|204|
|All three|14|4|8|141508|

The joint plan uses masks 1042, 1058, 1066, 2066, 3078, 3082, 3090, 3600. It needs at least eight calls for the distinct line-408 keys, so the count is independently optimal. Greedy also found eight here. Enumerating the projected shifts used dimension seven, 128 reachable shifts and peak 512 DP states. Discovery can dominate enumeration on this small file. The cover stage examined 2,430 candidates at radius four. These are algorithmic counts without a time or economic claim.

In a fresh private repository, a guarded Vepo batch pinned the eight mixtures and twelve targets as inert text. All 20 full reads and 60 native line reads matched reconstruction and every present target key occurred in a chosen projection. The 87 Vepo calls include controls. No hidden verifier was executed. The hypothetical eight experiments are vector calls, distinct from the 60 native scalar reads. Initial fixture a1817bc505a3aad91005bd0c33ab8bf43d77dcb9e8f68dd44d377245d1caa16a, saved b036bb5e1507518ff177f8e17feab4054769eff4a65d7b513d1962c6fd0d3245.

## Replay

Git d6036f206787580a4b0f6d8548b43e1579589ecf and source endpoint 576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a. Research Delta c79b78c288302b3704439df8ea4c6734a1cd63fc8156aa15ddedcca960e8c7ae unchanged. Python 3.13.12 and clean Vepo 2bb27f6. Frozen dependencies cut01 and suite04. Experiment manifest SHA-256 3e57d26047414b596fe1b3f51dcad0ec2bd5e9bce5d873cfc13739ad3d8b3b60. Fresh IDs vary. Three direct tests passed. Inference costs unknown.

    E="$HOME/repos/vepo-research/II - Possibility/Experiments/cover07"
    (cd "$E" && shasum -a 256 -c EVIDENCE.sha256)
    bash "$E/replay.sh"

The next test is to admit one additional dependency per key and bound how quickly the best plan becomes invalid when this dependency cannot be determined before the call.
