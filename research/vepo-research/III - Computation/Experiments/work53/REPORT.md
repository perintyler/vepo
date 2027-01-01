# Finite worker pools and ordered observations

Consider path51 (b1e243a92c779429fc83d13637bf77459226f5cb30df52fdf20148703ac693ce) with no prior bound on the number of untested leaf coordinates. Every unknown read-once binary subtree on d bits may stop at any node. Every synchronous batch may contain at most P≥1 complete probes. Each probe returns the ordered tests on its path and terminal label. Require one observation per leaf, never duplicate, correct on every tree. Assume unit duration, arbitrarily many distinct labels and deterministic available resources. Reference rank47 be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb op3194 is unbuilt and this paper model makes no claim its native proposals have equal duration or that the tape implements a decision tree.

## Exact minimax rounds

After merging returned paths the frontier consists of disjoint untouched subtrees. At most one probe per subtree is universally safe since the subtree could itself be a leaf. Conversely, distinct subtrees cannot share a leaf. Probing a subtree with m free bits and a path testing l new bits creates l fresh siblings of dimensions m−1 through m−l. No untested cube expansion is needed.

For a frontier F of dimensions m let W_h = Σ_{m in F} Σ_{j=h}^m binom(m,j). The optimal worst remaining rounds are

    B(F) = max_{h≥0, W_h>0} h + ceil(W_h/P),

with zero for an empty frontier. Initially F contains just d. A minimax policy on *every* residual state probes the P largest remaining dimensions or all if fewer, with arbitrary tie breaking and arbitrary representatives.

Indeed, on the full singleton completion the job exposed by an m-bit root creates one job of every smaller rank. This out-tree has binom(m,j) jobs at depth j by choosing j decreasing ranks below m. No direction choice changes the shape. Thus W_h jobs cannot run in the first h rounds, proving necessity. For sufficiency after probing the chosen set S,

    W′_h ≤ W_h − Σ_{m in S} binom(m,h).

For each fired root the remaining full subtree tails shift down by one depth, and shorter paths can only delete jobs. If the subtracted sum is at least P, this h's deadline drops by one. Otherwise every root of dimension ≥h was fired, since otherwise P summands would each contribute at least one. Hence W′_h≤W_{h+1} and this deadline drops as well. This direct online potential proof is a Lean target. It adapts classical [Hu unit-time tree scheduling](https://peterhuistyping.github.io/CPU_Scheduling_Review/Sched/SMP-1961-USA_Hu-ParallelSequencingAssembly.pdf). A fresh Sol review derived the same optimum via a reversed deepest-ready schedule on the full template. The online priority avoids constructing that possibly exponential template.

With L actual leaves use a trie of returned tests and a queue of untouched branches by remaining dimension. A heap costs O(log(L+1)) per insertion or pop. Each branch becomes one probe and path synthesis and merging take O(d+1) word work per probe. A full binary tree with L leaves has 2L−1 nodes. Total O((d+1)L) word work plus oracle, binding, labels and reporting, with O(L) trie and queue nodes plus simultaneous path buffers and output. The exact formula need never be evaluated by the scheduler.

## Sharp instance gap

For each instance compare to its fastest policy among those safe on every tree. Such a policy may favor the best possible initial guesses for this tree but can only probe one per untouched branch. Its time is ≥1+ceil((L−1)/P). A policy that knows the whole tree and can immediately probe unrelated labels has a different benchmark.

The best deterministic worst competitive ratio equals

    max_{0≤h≤d} (1+h) / (1+ceil(h/P)).

Any work-conserving policy uses at most L rounds and at most d+1+floor((L−d−1)/P). Indeed let b be the number of nonfull rounds. Each fires all active roots, decreasing maximum remaining dimension, hence b≤d+1. Since each uses at least one probe, P times the number of full rounds plus b is at most L. For L≤d+1 take h=L−1. Otherwise put q=ceil((L−1)/P)≥ceil(d/P). The numerator is at most d+1+q−ceil(d/P), giving a ratio no greater than at h=d.

Conversely take a comb of height h, one continuing child and one leaf at each internal node. For any deterministic policy choose the continuing bit opposite its next guess in the current branch, fixing a single tree inductively. It takes at least h+1 rounds. The instance-favored policy follows the whole spine first and probes the h remaining side leaves in ceil(h/P) further rounds. This proves equality. The independent audit found the same obstruction for P≥d.

## Unlimited workers and random guessing

With P≥2^d and d≥256 the optimal worst expected competitive ratio against the same instance benchmark is (d+3)/4. On a uniform random comb of height d with fixed split indices and independent continuation bits, the first probe at each new node misses that continuation with probability 1/2. Every wrong guess before the final test adds one predecessor probe on the way to reaching that test. The sibling of the final test still needs its own later observation. Expected rounds are at least 2+(d−1)/2, and the benchmark is two. Averaging gives a fixed hard instance even for randomized policies.

For the upper bound probe all frontier branches using fresh uniform completions. At each internal node the first probe chooses a preferred child. These bits have the law of independent fair coins since each test reads a distinct fresh coordinate on a path. A leaf is acquired at round one plus the number of nonpreferred edges on its path. Minimize that maximum over preferred choices to get the instance benchmark after adding one. All preferences can be realized by a universally safe policy favoring a chosen assignment for each exposed prefix. This minimum is the [Horton–Strahler number](https://arxiv.org/abs/2010.08613) with leaves zero. Prefer the child of larger number, increasing by one when tied.

Benchmark one is trivial. Benchmark two allows only a comb, and uniform guessing achieves the stated bound there. For benchmark three, encoding leaf paths by deviations from optimal preferences gives at most 1+d+binom(d,2) leaves, since a path has at most two deviations and the positions identify the leaf. Each random path count has binomial law with at most d trials. The exponential moment bound for centered fair flips gives expected maximum at most d/2+√(d ln L /2) by summing moments and optimizing. No independence between leaves is needed. For d≥256, L≤d² and √(ln d /d)≤1/4, so after adding one and dividing by three this is below (d+3)/4. For benchmarks ≥4 even d+1 rounds suffice. This proof concerns no-duplicate randomized schedules, allowing variation only in acquisition time.

## Evidence

Python 3.13.12. Run python3.13 -B queue.py | diff - first.txt and python3.13 -B combs.py | diff - combs.txt. Exhaustive scheduling DP on full completions checked 57 small frontier and capacity cases reaching 87 memoized states. Nine controls include d=10,P=32 with 1024 singleton observations in 34 rounds for largest-first, 36 for smallest-first and 38 with level barriers. At P=256 the three tie at 11. At d=10,P=32 stopping with two coordinates still free took 256 probes in 10 largest-first rounds. A comb exposing just one test per successive probe took 11 rounds on 11 leaves. The second harness checks all earlier comb preference patterns through height ten and the deterministic upper ratio inequality on counts up to twice the height. Its P=3 rows put the deterministic finite-worker ratio and the unlimited-worker random comb ratio in distinct columns, with different worker assumptions. The d=256 three-round upper estimate is about 55.16 vs 64.75 on combs. Charges 85538+19994 model events. Excludes sorting and reference container overhead, actual implementations of worker synchronization, native parsing, costs of diagnostics and elapsed time. Inference cost unknown.

The next engineering question is whether bounded parallel work can preserve a deterministic diagnostic order, a hard budget and the same failure visibility as a serial enumerator.
Evidence manifest SHA-256 71ffb9013acb7a3c29a6c0e115a5470d785ee923caee821e314d683a16b9d2e8.
