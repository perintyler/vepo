# One bit has zero marginal value in the four-task optimum

After verified R12 manifest 6d68525dc53ed0a10e6e07e0066aa46a07e6f627896505aff4ddebd50042d37d, both uniform-first comparisons stood below a biased witness. Here is the global comparison.

Four tasks, eight workers, two iid waves. The first length a and law are arbitrary before the draws. One bit informed by all first attempts selects one of two arbitrary common laws for the remaining b=8−a independent draws. No further observations or shared future randomness. Success means attempting all four. Independent public coins may be fixed. Count one broadcast.

**The maximum success probability with either zero bits or one bit is exactly 602/729.** This is a finite computer-assisted theorem. Allowing the first law to be chosen matters. In R12, uniform first and one bit achieved at most 1621/2048. The gain in the released biased example can be obtained entirely by designating a single first task in advance.

## Attainment and endpoints

Assign the first task deterministically. Send no message. Seven uniform draws on the other three succeed with probability 1−3(2/3)^7+3(1/3)^7=602/729. This is also the upper bound with one first draw by optimal uniform collection on the three remaining tasks, even when their identities are known. See [Anceaume et al., Theorem 2](https://arxiv.org/pdf/1504.03878).

At seven first draws the two possible last actions may both be deterministic by fixing independent draw tapes for the two options. They can be taken distinct since an additional choice cannot hurt. Completion requires hitting both other tasks and at least one member of the selectable pair in the first seven draws. These are three disjoint categories and the condition suffices. The same bound applies and uniform category mass attains it. The separate one-wave cases a=0,8 give 5103/8192 by uniform collection.

## A rational upper certificate on all remaining laws

It suffices to bound each fixed split. The script names below refer to the indicated frozen evidence. The first-law simplex is covered by subdivision. Second laws are bounded by a finite relaxation. Every successful comparison is integer arithmetic.

| a | b | n | Certificate | Distinct first coefficients tested |
|---:|---:|---:|---|---:|
|2|6|6|F35 simplex.py, sorted|43|
|3|5|7|F36 align.py, aligned|62|
|4|4|8|F36 middle.py, aligned|199|
|5|3|5|F36 tag.py, tagged|1900|
|6|2|5|F35 charged.py, sorted|922|

### Second laws

Sort each candidate law separately, p_1≥…≥p_4 and p_5=0. Draw a prefix size k with probability k(p_k−p_{k+1}), then a task uniformly inside that prefix. Telescoping restores the original probabilities. See [Jankowski and Wellner](https://arxiv.org/pdf/0910.3221). Generate n independent prefix sizes per arm and reveal the two multisets before choosing an arm. Take b entries uniformly without replacement from the chosen multiset, drawing each task freshly within its prefix. An uninformed controller recovers the original law. This adapts Possibility R12's finite exchangeability bound to conditional uniform components.

Maximize over the revealed lists, a valid upper bound. Given a pending mask M, the better conditional completion probability upper bounds every use of the bit, including rules depending on the order of first observations. Compute the profile indexed by all 16 masks for each arm. At length b count task sequences by a recurrence starting with all tasks missing, clearing a uniformly selected prefix member at each step using integer weight 12/k. Sum final counts over masks disjoint from M. For n>b sum recursively over deletion of one position. The scale is 12^b n!/b!, because every retained subset occurs (n−b)! times. The separate direct implementation enumerated position subsets explicitly and computed their profiles by inclusion-exclusion.

### How labels constrain the two arms

* Sorted. Within each size pool the two profiles and keep the largest entries up to the number of masks. Each top-j sum dominates the top-j sum of the actual maskwise maxima. Match to the sorted descending first-mask weights. Summation by parts proves the upper bound. Any profile dominated on all such prefix sums can be removed. Each pooled top-j sum is a maximum over all splits of j between arms, so the same pruning is valid before merging.
* Tagged. Keep a fixed early task's identity by sorting separately according to both size and whether the task is missing. Try every rank for this task in each later law. Test the same pooled relaxation within each class. This solved split five with only two extra latent choices where the untagged method still failed with five.
* Aligned. When the pooled upper bound is too high, enumerate the 24 relative orderings of the two arms and take maxima on the same masks. If sorting these maxima by size still leaves a possible violation, enumerate all 24 simultaneous relabelings of the first weights. This remaining maximization is exact at the given latent lists and first coefficient. At split four, n=6 still admitted an optimistic vertex. With n=8 the entire bound passed. No failed relaxed vertex is a feasible policy without an additional argument.

### First law

By global relabeling start with the sorted probability simplex, whose vertices are the four uniform prefix laws. Cover by smaller simplexes. Inside any given cell an iid first law can draw an independent vertex index before each draw, using its barycentric probabilities. Condition on the unordered multiset of a such choices. The distribution of the resulting pending mask is independent of their order. It is computed by propagating mask weights using each vertex's integer coordinates. The denominator is the product of their sums. Grant the controller knowledge of this multiset, bounding every weighted completion score by the corresponding second-law procedure. With vertex coordinate sums d_i the integer acceptance condition is

    729 · score ≤ 602 · 12^b · (n!/b!) · product d_i.

If all coefficients pass, all mixtures in that cell pass. Otherwise subdivide an edge at the exact midpoint, replacing either endpoint in the two children. Their union covers the parent. Vertex sums are 12 times powers of two. Floating priorities only choose the edge. An inconclusive vertex or depth stop propagates as a failure to certify. A printed None proves that all terminal coefficients passed for that split. This is a [Bernstein enclosure](https://d-nb.info/1151075027/34#page=82) of the probability objective with finite upper bounds on its coefficients.

## Evidence and limits

Sol tag_review checked the relaxation and suggested a marginal distribution integral for fixed arms. Fresh Sol proof_audit separately read the code and output across both experiments and checked scaling, assignment coverage, packed prefix dominance and subdivision. Its review was static. In F36 direct.py separately checked 16534 subsamples and two collections of 2187 endpoint words. Both attainable strategies succeeded on 1806 words per collection. The aggregate F36 counter reached 141614 under 170000, including reserves. It counts generated profiles, pairs, coefficients and specified checks, excluding individual operations in each scan. F35's own count and failed attempts remain separate. No runtime, inference pricing or native behavior claimed.

F36 manifest db2aa30de77a98ac352d9e05fdec544556d5273aa3cfe69a3f07594a3bc424ff and F35-uniformity manifest e28826133870864819b3c7ed3311113812a655a3e7680b6e27f12063e8dd5fb8. Follow the two REPLAY.md files with Python 3.13.12 in fresh temporary directories. Use only the two specified F35 passes for the outer splits. Unchanged Delta 1e50245af97eba79149322beb717679fd999066e6045f7a162a3f515911fc05e, Git base d6036f206787580a4b0f6d8548b43e1579589ecf, clean 2bb27f6.

Is the zero marginal value structural, or can a single bit change the limiting success probability near the ordinary collector threshold?

