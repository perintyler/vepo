# When a common request sequence becomes nearly optimal

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. M independent identically distributed finite groups share k global calls with a finite menu of words W. Each symbol is a common path. Local actions choose rows in each group, possibly none, with global past feedback allowed. Every outcome and evidence obligation is local. Correctness is required on all product inputs. Assume full support on local operational types, minimum atom p>0, and local total position costs in [0,C]. Fix inert payloads when they do not affect the evidence obligation. Assume at least one feasible fixed word. Let v be the minimum expected cost per group for one fixed word with optimal adaptive local actions. The adaptive schedule chooses its next common symbol as it observes previous responses.

## Entropy bound

Write J for the realized word and H(J) for entropy in nats. For any λ>0 with λC≤−log(1−p), every correct adaptive schedule has expected per-group cost at least

    v − H(J)/(λM) − λ C²/8.

Consequently for sufficiently large M the saving is at most C sqrt(log |W|/(2M)), by optimizing with log |W| in place of H(J). A single minimizing word attains v. The result uses ideas from [exponential risk-sensitive control](https://gwern.net/doc/statistics/decision/1983-howard-readingsondecisionanalysis-v2.pdf#page=417) and [information-theoretic selection bounds](https://proceedings.mlr.press/v51/russo16.html). The point here is the exact product argument despite feedback between groups and hard correctness.

Force a word w, replaying the global policy on histories where its choices agree and extending arbitrarily elsewhere. For a group use reward exp(−λ cost) times the indicator that the required evidence was acquired. Conditional on a full transcript, the remaining group posteriors factor. Indeed each local input consistent with its own history can be independently substituted and the same joint actions follow by induction. Thus a realized successful transcript of the adaptive algorithm needs no nonlocal evidence for a local result. For the forced word the best expected product reward factors exactly by backward induction. At the last step the rewards are products, and the expectation of a product of local continuation values factors for each joint action. Maximizing factors separately is achievable. Randomization cannot help this maximum.

For any deterministic one-group policy missing a required type the expected reward is ≤1−p≤exp(−λC). For a correct one it is at most exp(−λv+λ²C²/8) by Hoeffding's lemma. This bound therefore applies also to infeasible words. On the event J=w the forced policy executed exactly the original actions, so

    Pr(J=w) E[exp(−λ total cost) | J=w] ≤ exp(M(−λv+λ²C²/8)).

Jensen, logarithms and averaging give the result. No independence between candidate replays is assumed. Sol independently derived a penalized martingale argument with a larger coefficient, a counterexample when the correctness domain includes zero-probability types, and a tight general two-round example. Observe M independent fair local signals, then globally choose one of two exact modes costing one when it agrees, two otherwise. With X signals of one kind the adaptive saving is |X−M/2|, order √M total. Exactness remains compulsory. This example is a finite control model, separate from Vepo.

## Square computation

Uniform independent gates in front167, groups have disjoint class identities. For a fixed word on x,y one may postpone every purchase through a known-live row to that path's last slot, possibly avoiding the purchase entirely. Class contents reveal no gate. At the final occurrence all currently required missing classes of that path must be purchased even if also querying fresh candidates, since every fresh candidate could fail. This leaves only the fresh subset choice. The test uses a DP over untouched rows, incident and observed classes and remaining word, with impossible terminal states rejected. Costs are summed over all 64 masks and measured above the certificate sum 424. Swap x,y by graph symmetry.

| cap | adaptive excess | best fixed excess | one optimal word |
|---|---:|---:|---|
|2|72|72|xy|
|3|24|45|xxy|
|4|8|11|xyyx|
|5|2|4|xxxyy|
|6|1|2|xyxxyy|
|7|1|1|xxyyxxy|

Thus even with many groups the distinction between six and seven common calls survives, whereas holding six calls and switching adaptively loses its single-group advantage asymptotically. Conditional optima can vary discontinuously with the word order. switch.py found no differing conditional cost vector across tied optimal words using the same first action through cap six. This is only a first-stage check.

Python 3.13.12. Run python3.13 -B test.py, more.py and switch.py separately. more.py extended to seven slots and included winning-word replays, 2179088 outcome transitions and 88903 cached states. Adaptive comparator front167. No native executions this cycle. Next classify when the √M benefit is attained versus a faster decay. Lean candidate is the nonnegative product Bellman inequality with forced histories.
Evidence manifest SHA-256 7d614f120a719b014db3c1e459c8a27864ed8e229cf87753bb453f473d62ec76.
