# Optimal fixed starting states under uncertainty

The workload is any convex mixture of requests for the older endpoint, the newer endpoint and a uniform legal ideal. Choose one source in advance and compare expected unit edits to the source optimized for that mixture. For each fixed strategy, worst regret occurs at a corner. Against any one rival the excess cost is affine, so maximize over the corners then over rivals. This is a specialization of [min-max regret optimization](https://www.lamsade.dauphine.fr/~bazgan/Papers/EJOR07.pdf) using the uniform sums of median198 and branch199.

Distance to empty equals the number of selected global minima. Each requires its own reset and together they suffice. Dually count missing global maxima for full. Accumulate those costs in the unary source diagram, retaining minimum uniform regret, one witness and full multiplicity per endpoint pair. If a uniform range exceeded the robust bound, counting all ties would require extra threshold propagation. The actual span was strictly smaller than even the mixed bound in all sixteen cases. Thus it suffices to count endpoint-optimal strategies and the mixed endpoint lower bound is itself attained. For that bound convexify endpoint pairs and minimize their maximum. A vertex or a segment hitting the diagonal suffices. Randomization means selecting the initial state before the workload is revealed.

|Pair|Better endpoint regret|Best fixed regret|Ties|Best randomized regret|
|---|---:|---:|---:|---:|
|021|12|6|364|6|
|402|3|2|55|3/2|
|513|6|3|10|3|
|604|7|4|675|7/2|

Every pair improved strictly over its better endpoint. On 402 the uniform bound misses the mixed threshold by only 0.038974 edits. The 021 witness 144027331854325128364031 reaches each endpoint in six actions, replayed in extra.log. On 513 no uniform median is endpoint-optimal. The 14 other unsplit cases admit simultaneous optima. This joint property was not resolved on 021. Sol's four-star example in REVIEW.md was checked symbolically and its component by BFS. All 64 small cases passed including exact tie counts. The phenomenon need not generalize to actual demand.

A total of 155922 label transitions on the 15 projected diagrams after median compilation, plus 16248 on 021 using the legal domain of the direct diagram. At most 12986 simultaneous labels. No elapsed speed claim. At 97e3b069673bdb3cd2045442ef50016795a28de8b6257b4f1d8fd4a063d2af3c, cached words193 order_pairs inputs. From Slot with E this folder use bash "$E/replay.sh". Stages separately exercised and wrapper syntax checked. Evidence 43f4b5c2f6533bd8f4893fe46b6d16bd869c8e414b839b3817f99127b6ba32b4. Next test whether the endpoint guarantee breaks on a broad middle layer with one common prerequisite and two common dependents.
