# What must a reusable key preserve?

Start with the [history and observer guide](GUIDE.md) for the deterministic contract. This supplement covers a finite family of candidate populations. Each candidate supplies a list of reports. Occurrences are equally likely within a nonempty list. Reports may repeat. An empty list contributes zero weight to count comparisons and has no uniform probability distribution.

## A worked example

Suppose two branches A and B both return marker 1 for the requests the caller makes. Population L contains A, A, B. Population R contains A, B, B. Caching a single answer for this marker preserves those responses. An observer distinguishing L and R guesses L on A and R on B, with success 2/3 under both. With only the marker the observer receives the same value every time and cannot exceed 1/2 worst-case success. Recording which branch produced the marker matters if that second use is promised.

For comparison take L with A, A, B and R with A, A, A, A, B, B. The proportions now agree. Within the merged key the conditional probability of A is 2/3 in either population. A simulator can draw uniformly from three entries A, A, B. For two independent reports, nine equally likely entries are necessary and sufficient to simulate the pair while preserving both keys. This requirement concerns exact reconstruction. An estimator with a particular tolerance can use less randomness.

## Choose a theorem

All names below are relative to `Occupancy`.

| Guarantee | Lean entry point | Boundary |
|---|---|---|
| Preserve all aggregate decision risks | `Posterior.checkRisk` | Integer losses, nonempty action type, deterministic policies compared for each multiset prior |
| Prove a bad key loses information | `Posterior.binaryLaw`, `Posterior.bound` | Two candidate rows and two actions suffice. Positive integer penalties are bounded by the opposite row lengths |
| Restore a full report from its key | `Posterior.Restore.feasibleLaw`, `Posterior.Restore.costLaw` | Positive number of uniform seed positions. Preserve the observed key on every output |
| Match report distributions while allowing the key to change | `Posterior.Restore.freeLaw`, `Posterior.Restore.gap` | Existence for some seed size agrees with universal risk preservation. The minimum seed size may shrink |
| Restore an ordered sample | `Posterior.Restore.seedProduct` | Independent draws with replacement, same key applied to each, one joint uniform seed, keys preserved |
| Preserve exact answers and decision risk together | `Posterior.Combined.minimum`, `Posterior.Combined.smallest` | Coarsest partition and fewest distinct entries on the pooled support |
| Transfer history queries and a selected cache plan | `Posterior.Combined.tagged`, `Posterior.Combined.transfer` | Tagged shared decisions, supplied acquisitions, adequate capacity and a bound on the entire ticket's weight |
| Check whether a coarsest key exists at fixed seed size | `Posterior.Combined.residual`, `Posterior.Combined.noTop` | Abstract closure over admissible keys. A coarsest one can fail to exist |

## Read the assumptions

For every observed report form its column of occurrence counts, one entry per candidate. Two columns are proportional when every two-row cross product agrees. `Posterior.test` checks that condition within each key. It handles zero entries and omits reports absent everywhere. For normalized rational prior probabilities divide each weight by its row size and clear denominators before using a multiset prior. A decision rule may depend on this prior and the loss function. Universal risk preservation means that for each problem a key-based rule does at least as well in aggregate.

`Posterior.Combined.joint` pairs a supplied deterministic code with a vector of normalized counts. It uses one common integer scale. Two reports with the same code can share a ticket exactly when their supported columns are proportional. The deterministic code for a history is the ready-request closure together with the status schedule, including refusal payloads. Equal history signatures and equal schedules suffice for equality of that component. Dropping a refusal tag can break the guarantee. The profile can require extra space. Count entries and check byte weights separately.

For key-preserving reconstruction take each report's count divided by its key group's size in that population. Reduce these fractions and take the least common multiple of their denominators. With proportional columns exactly the positive multiples of that number work. This counts equally probable seed entries. No bit or entropy bound follows. Zero draws produce the empty word and need just one entry. The product theorem does not authorize reusing the same sampled seed index independently at every time.

For a small finite problem, `Posterior.Combined.chooseKey` searches for a coarsest key at a prescribed positive seed size. It enumerates tables on the pooled support. `Posterior.Combined.chooseLaw` checks existence and `Posterior.Combined.certified` covers a returned table. The return type is `Option (X → Option X)`. Outer `none` means there is no coarsest admissible partition. Inside a returned table, `none` is a valid class label. Replacing it with each original input can split the class. Keep the result as a table. The search is exhaustive and intended for small supports.

## Estimating a marginal gain

The target is the expected increase in distinct words from draw b to draw b+1. With T equally likely positions, each word of multiplicity m contributes (m/T)(1−m/T)^b. The Lean `Marginal.gain` multiplies the total by T^(b+1). Compare scaled numbers across populations with common T for a common conversion. The tolerance includes both endpoints of the quarter-relative interval. In these fixed-sample tests a single seeded estimator must succeed in every population.

* For arbitrary finite lists with different report frequencies, start with `Marginal.Stop.Many.Tables.checkLaw`. Its exhaustive deterministic tables allow mixtures.
* For indexed reports or anonymous pairs of word and exact count, use `Posterior.indexedRun` or `Posterior.countedRun`. These allow overlapping answers. `Posterior.tallyLaw` computes the scores by intersections of one-step alphabets without building whole samples. The table and elimination problems can still become large.
* For disjoint intervals use `Hall.Seed.Powers.compare` or `Hall.Seed.Anonymous.exactCounted`. The input promise is essential. With indexed reports, three seed entries suffice at success 2/3 whenever any finite seed works. See `Hall.Seed.twoSeeds` and `Hall.Seed.noThree` for the failure of that shortcut when occurrence positions are hidden.

## Reproduce

From the private Slot root with the pinned Lean wrapper and Python assertions enabled, run

    python3.13 -B research/lean/library.py plan Occupancy.Posterior.Combined.transfer
    python3.13 -B research/lean/decision_controls.py
    python3.13 -B research/lean/audit.py

The first command lists dependencies. The second compiles one temporary dependency tree and runs eleven controls. The third rebuilds the entire corpus and checks named theorem axioms. The joint cache control gets marker values and parent edges from a disposable Vepo fixture. Its candidate weights, adaptive questions and injected error codes belong to the model. The fixture does not validate a native statistical cache, an online eviction strategy or a way to skip acquisition.

For the statistical background see [Blackwell, Comparison of Experiments, §4](https://digicoll.lib.berkeley.edu/record/112749/files/math_s2_article-08.pdf#page=3). The allocation arguments specialize [Hall's representative theorem](https://deltadbu.github.io/UCAS_algorithm_course/Lectures/Hall1935.pdf#page=2). Dated reports under the Lean program directory include the release hashes, independent reviews, controls and limits.
