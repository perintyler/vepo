# Counting the observational quotient by local substitutions

Same nine independent whole-file products and fixed CLI root catalogs as detect180. Count all distinct complete spelling transcripts, identifying mixtures with identical lookup answers. Under a uniform prior on source mixtures compute expected remaining uncertainty after the transcript is known. The prior is a control. The prediction of at least five cases below 1% fails. Only 021 and 513 meet it.

|Triple|Distinct transcripts|Percent of source count|Class sizes represented|Remaining bits|
|---|---:|---:|---:|---:|
|021|31255372473011821647979391050631102941102080|0.000098|10|20.586|
|604|1548498258282784618237132800|1.503|9|6.678|
|513|539689578777280512|0.760|6|7.444|
|120|52488|1.389|3|6.837|
|144|4331667456|1.555|8|6.476|
|168|359424|3.567|4|4.992|
|192|10616832|2.926|6|5.474|
|216|1679616|2.778|1|5.170|
|240|725594112|8.333|4|4.307|

## Eliminate multiplicity before counting outputs

This specializes [projected model counting](https://arxiv.org/pdf/1507.07648) using the product structure of deterministic transcripts. First compile name reachability from all roots at once with forward guarded propagation on reduced multi-valued decision diagrams. For two versions of file p, disjoin the reach predicates of names at which the answers differ. Restrict to the first version. The predicate is identical restricted to the second because the walks agree until a mismatch, checked by canonical node identity. For each actual digit, count all alternatives including itself that do not change the trace.

The class is the product of these per-file sets by the replay argument of savings182. Thus on each source the product of local sizes is the class size. Encode it using factors of 2 or 3 conditional on diagram predicates. Multiply factors with identical predicates, split independent support components, otherwise cofactor by the first digit. Sum branch histograms, counting unused digits by volume. If N(s) sources have size s, there are exactly N(s)/s classes there. Remaining entropy is the source-weighted mean of log2(s). Frequencies and divisions are exact. Sol's limit is a comparison of two otherwise hidden bits. Equality introduces a diagonal class of size two even though changing either bit alone is detectable.

Always-reached records give a lower count by multiplying local partition counts. Possibly reached records give an upper count. These agree only on 216. On 021 the interval runs from about 2.38e42 to 4.29e43. The exact calculation used 13230 forward visits, 835 diagram nodes, 1336 Apply cache entries, 19 product states, 44 retained bins and 90 histogram products. Of 455 conditionally reached names only nine nonconstant size factors remained. No source parser or runtime savings implied. In general both diagram size and product dependence can grow exponentially. All nine satisfy integrality and total volume checks. All 128 small cases matched direct transcript partition over 1956 assignments.

Private 14a9192bd4b9b8e66b594fd361501911c2830d8faad6620f67e140ff4fc10561, CPython 3.13.12 from Slot bash "$E/replay.sh" with service179's four caches. Stages exercised separately and wrapper syntax checked. Evidence 84f08a05fd518ec92af282a8dad30138c79e22be5a08957ff3073e1039357f33. Next check by a second construction selecting exactly one representative per class and navigate the quotient by dense address.
