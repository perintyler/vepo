# Three rounds suffice for exact Boolean counterfactuals

Foundations F02, 2026-12-19. Let N be n independently removable modules. A deterministic fixed verdict f on all removal masks is Boolean and has real multilinear degree ≤d. A query gives f(X) for |X|≤r. Recover all f(N minus i), the verdicts for retaining one module at a time. A batch can depend only on preceding batches. Assume fixed d≥1, d≤r<n−1. Write q=max(2,n/r), L=log n/log q. Logs base two.

## Theorem and interpretation

Worst-case deterministic exact query counts, up to factors depending only on d, are as follows.

| Batches | d≥2 | d=1 |
|---|---|---|
| One | q^d L | q L |
| Two | q^d + q^(d−1) log n | q + log n |
| Three or more | q^d + q^(d−1) L | q + log n |

At q near sqrt(log n) both successive gains diverge for d≥2. With r proportional to n, logarithmically many calls suffice versus linear for arbitrary rational degree-d scores (F01). The whole function can be recovered at these costs. This suggests scheduling a cheap first pass followed by tests chosen from earlier answers, if the assurance contract explicitly bounds the degree of the verdict. Even the OR of n binary flags has degree n. Thresholding a low-degree cost does not license this shortcut. Design time, input assembly, noise, execution latency, hidden dependencies and real-world degree are outside the theorem.

## Lower bounds

The zero transcript must cover every d-set to distinguish its monomial from zero, costing Ω_d(q^d). For a fixed a-set Y, form incidence columns of the other variables using just rows containing Y. For a uniform remaining variable, each such row contributes at most O_d((log q)/q) bits by binary entropy and its size cap. For large q the fraction is ≤2/q when n≥2d. Bounded q or bounded n changes constants only. Distinct columns require log(n−a) bits by entropy subadditivity. Each row covers at most O_d(q^(−a)) of all Y.

In one batch take a=d−1. Columns must be distinct because f=x_i product(Y) has target zeros exactly on Y plus i. In unrestricted adaptation take a=d−2 on the zero transcript for d≥2. Equal columns i,j hide x_i(1−x_j) product(Y), positive at the target omitting j. This proves the L terms. Dictators x_i force log n bits in all models. The first prediction missed this obstruction for adaptive d=1.

**Two batches.** Choose Y uniformly of size d−1 and pivot k uniformly outside Y. Consider the switch

    f = x_k + (x_i − x_k) product(Y),   i outside Y.

This includes the baseline x_k at i=k. On rows covering Y it gives x_i and elsewhere x_k. Among first-batch columns defined above let C_Y(k) denote the class matching k. For all i in that class the first transcript equals that of x_k. Targets distinguish them, since the only zero is at omission of i. Thus the second batch for x_k needs at least log |C_Y(k)| rows covering Y. For m first queries,

    E log |C_Y(k)| = log(n−d+1) − E_Y H(column | Y)
                   ≥ log(n−d+1) − O_d(m q^(−d) log q).

This follows by averaging the row entropies with the coverage fraction. Unless m already costs Ω_d(q^(d−1) log n), the expectation is Ω_d(log n). For fixed k the second batch on this transcript is independent of Y. Each row covers only O_d(q^(1−d)) of selectors avoiding k. Averaging again proves the middle row. A baseline first answer can therefore conceal which variable a later check must identify.

## Upper bounds

A degree-d Boolean function depends on at most K=d 2^(d−1) variables by Nisan–Szegedy. Indeed a nonzero derivative has degree at most d−1 and is nonzero on fraction ≥2^(1−d) by induction taking another derivative. Total influence is at most d by summing squared Fourier coefficients of the sign representation weighted by their support sizes.

**Separation tool.** There exist O_d(L) partitions into O_d(q) buckets of size at most floor(r/d) such that any set of ≤2K variables is injectively colored in some partition. Randomly permute into blocks of size max(1,floor(r/C_d)). A pair collides with probability at most r/(C_d(n−1)) when blocks have size ≥2. Choose C_d large for failure ≤1/q on one bounded set, then union bound over sets. Exhaustive search suffices to fix the family. Query unions of ≤t buckets in each partition. Two K-variable candidates agreeing there agree on all points of weight ≤t. Drop irrelevant variables from a distinguishing point and use a partition separating the joint support. Thus all coefficients through order t are identified by inversion, in O_d(q^t L) calls. Use t=d for one batch. The same argument works on a restricted universe and with an O_d(1) reservation of radius when r≥2K+2d. For smaller r ask the full degree ball once at O_d(q^d) cost.

**Two batches.** First identify the coefficients of orders <d as above. Let D contain variables in nonconstant such terms. In parallel take a fixed partition into blocks of size ≤floor(r/d) with O_d(q) blocks. Query all unions of ≤d blocks to get the polynomial after tying each block to one variable. A compressed coefficient sums all coefficients with exactly that block support. In batch two learn the restriction to each of these unions, outside bits zero, whenever

- fewer than d blocks are used,
- a block meets D, or
- the compressed coefficient is nonzero.

There are O_d(q^(d−1)) such unions, since at most K blocks contain relevant variables. Each union fits one query mask, so O_d(log n) masks per union suffice by the separation tool with constant bucket count. Every omitted d-block union avoids D. Restricted there, aside from the constant only degree-d terms occur. Each nonzero coefficient has the same sign, by evaluating on its own support relative to the Boolean constant. Hence a zero compressed coefficient on these d blocks cannot hide such a term spanning them. All coefficients are accounted for.

**Three batches.** First identify the low coefficients and D. Write H=N minus D. Second, for each A⊆D learn the difference f(A∪X)−f(X) on X⊆H. It has degree ≤d−1 in X, depends on at most K variables, and can be learned by paired separation queries at cost O_d(q^(d−1)L) including all A. Also query f on unions of ≤d blocks partitioning H as before. On H alone the only possible terms are a constant and at most one degree-d monomial. All nonzero coefficients would have the same unit sign and their sum at H must keep f Boolean. If present the minimal deviating block union contains its support and fits r. Third, use O_d(log n) separating queries within it to identify the monomial. This recovers f everywhere by adding the learned differences. For d=1 use the same constant-plus-single-variable observation directly, asking blocks and the empty set together then coding within the active block.

## Disconfirmation, review and replay

Fresh Sol review rejected the original d=1 adaptive formula at q near sqrt(log n). A second fresh Sol review confirmed the two-batch conditional entropy argument. See review.md for alternative routes. The replay implements small exact specializations using explicit submasks for local recovery. It tests every ≤2 degree Boolean table on four bits (222 of 65,536), with four embeddings into eight variables. This includes dummy variables and cancellation. There were 888 embeddings per radius and 279,058 design calls including 18 degree-one controls. All isolated predictions matched. At r=4 totals in batch order were 32,856, 30,976 and 25,224. At r=6 the two-batch total of 33,900 exceeded the one-batch 32,856. At r=2 all used 37 per case. These implementations demonstrate correctness, with no assertion of practical superiority. All 190 first batches consisting of two distinct triples on six variables required at least three further rows by the switch incidence test, over 16,620 class entries. Neither exhaustive over large n nor an empirical asymptotic proof.

[Chiarelli, Hatami and Saks](https://arxiv.org/pdf/1801.08564) sharpen the bounded relevance theorem used here. [Bshouty and Costa](https://arxiv.org/pdf/1706.06934) study exact junta learning and rounds with unrestricted membership queries. [Gandikota et al.](https://arxiv.org/pdf/1708.03429) use entropy for sparse group tests with OR outcomes. Here the radius restriction, real degree, arbitrary Boolean interactions and isolated target together yield the switch lower bound and matching three-stage law. This is a synthesis and scoped theorem, without a claim of first discovery.

Private F02-bits, Python 3.13.12, no seed. Evidence manifest SHA-256 fe2c12945d998b83ffae036e4873d3dc7a26b70f9c6a8234c68db9c66b13b3f6. From the run folder execute

    shasum -a 256 -c EVIDENCE.sha256
    python3.13 -B replay.py | diff - results.txt

Read-only vfr-1219-foundations 576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a, Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6. Inherited Delta configured check exit 101. Formatting and Clippy passed. 62+2+1+7+6 passed then 20 passed and three failed in capture_off_isolation. Two explicit nested sandbox denials and one missing file. Later tests unrun. No Rust edits. Direct proofs and Python checks separate.
Next ask whether allowing a third verdict restores the one-batch cost even with feedback.
