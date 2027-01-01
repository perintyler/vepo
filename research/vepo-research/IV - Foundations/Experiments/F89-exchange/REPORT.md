# A single compulsory exchange changes the audit law

Two groups of m≥5 named paths each. Stable fault bits. A legal mask is any subset of either group with exactly one path exchanged across groups (take subsets after exchanging). Two adaptive calls, each returning all requested named bits. Private coins, entire input fixed first. Report the whole fault set. Require certainty on empty and singleton inputs. Maximize total expected path submissions saved relative to checking all paths once, summed over the 2m singleton inputs.

**Theorem.** With error at most 2/m per double the optimum is 4m−2. With that cap on every larger-than-singleton set the optimum is

    89/5                                               m=5
    3m+3 + 4(m−4)/(3m(m−2))                             m≥6.

With unrestricted masks the two risk criteria have the same optimum 4m−2 by F88 (two balanced blocks isolate m²≥4m−2 pairs). With the exchange restriction the extra cost is m−5+O(1/m), approaching half a path per singleton. No computational limit on guesses. Restricting the answer to observed positives gives exactly 3m+3−4/m under the stronger risk criterion.

## Counting lower bounds on work

Fix the random tape outside a common null set. The empty input forces coverage by complementary full swapped blocks, since a missed singleton would be indistinguishable. Write the first block as regular paths A except x, and one isolated path y of B, according to the tape's orientation. Singletons outside this block cannot save work. Each omission after a first singleton hit i forces an error on the double formed by i and the omitted path, with no double charged twice on one tape. Repetitions only increase work. The total double budget is 4m−2 and cross-group omissions contribute at most 2m. Regular same-group omissions contribute at most m−1.

Let d be the number of B peers omitted after seeing only y faulty. Write s=m−1−d. Consider the full B fault input and B with one or two members missing, always keeping y faulty and A clean. Let e_j count errors among those missing j members. Adding risk limits over both possible orientations gives

    E e_j ≤ (4/m) C(m,j),     j=0,1,2.

This bound holds without symmetrizing the algorithm, since every tape contributes a subset of the tested inputs. If only seen positives may be reported then d≤(m−1)e₀. At m=5 even arbitrary guesses satisfy d≤3+e₀ since s=0 forces the singleton answer.

For arbitrary guesses let H=C(m−1,2) and c=(m−3)/H. We claim

    3d ≤ 2(e₀+e₁) + c e₂.

When s=0 all three classes fail and equality holds. When s=1, the case where the sole sampled peer is clean forces the singleton answer. With the sampled peer faulty only one completion can be correct. Hence e₀+e₁≥d+1 and e₂≥H−1, sufficient since c≤1. For s≥2, put L=C(d,2)+sd. We have e₀+e₁≥d because d+1 inputs give an all-positive sample. Also

    e₀+e₁+e₂ ≥ d+L.

Indeed on the all-positive sample at most one of 1+d+C(d,2) completions succeeds, and on each single-missing sample at most one of 1+d succeeds. At s=2 add one more failure, since both sampled peers missing forces a singleton output when d>0. Here L+1=H, giving the claim. At s≥3 it suffices that cL≥d. This follows from (m−3)(m−2+s)≥(m−1)(m−2). Taking expectations proves the upper bound on savings.

## Attainment

Choose orientation uniformly and exchange independent uniform members. Whenever the first reply has zero or multiple faults inspect the entire complement. After a regular singleton hit skip x and, with probability α=2m/(m−1)², skip all remaining B as well. Otherwise inspect the remaining B. Report observed positives unless specified below. Skipping an empty call is allowed.

After the isolated hit y always inspect x. For doubles alone skip every remaining B. For the all-count observed-only policy skip every remaining B with probability β=4/m and otherwise read all. For unrestricted answers at m=5 skip every remaining B with probability β, otherwise inspect one uniform B peer and infer all unqueried B faulty if that peer is faulty.

For m≥6 set λ=(m−4)/(3(m−2)). Use the following mutually exclusive actions after the isolated hit.

* With probability (1−λ)β skip all B peers.
* With probability λβ inspect two uniform distinct B peers. With both faulty guess all unseen B faulty except one uniform unseen B. With one faulty guess all unseen B faulty.
* With probability 2β/(m−2) inspect two uniform distinct B peers and guess all unseen B faulty if at least one sampled peer is faulty.
* Otherwise inspect all B.

Unspecified unseen paths are declared clean. No unobserved fault is inferred on a nominal input. Total assigned probability βm/(m−2)≤1. The expected d is 4+λβ by substitution. The regular contribution is m−1+2m, as required.

## Risk verification

Conditional on an orientation's group counts a,b in A,B, regular errors contribute

    (m−b)/m times [2/(m−1) if a=1 and b>0, 2/m if a=2, zero otherwise].

Isolated errors contribute (b/m)f_b times 1 for a=0, 1/m for a=1 and zero otherwise. Here f_b is zero below two. For doubles-only it is one thereafter. For observed-only it is β thereafter. For the guessing strategy at five it is one until f_m=β. At m≥6 it is 4/(m−2) through b=m−2, then 4/(m−1) and β. Indeed no partial action can infer two or more missing peers correctly in that range. With exactly one missing peer among m−1, the exception action succeeds in three cases in expectation (the two sampled positions and the correctly guessed position), the fill action in two, and the skip action never. With none missing only the fill action succeeds among partial actions.

Average with swapped counts. Pure pairs have risk (1+f₂)/m. Larger pure sets have risk b f_b/(2m)≤2/m under all-count policies. Mixed (1,1) attains 2/m. At (1,2) the sum is (m−2)/(m(m−1))+(m−1)/m²+f₂/m²≤2/m. At (1,b≥3) the bound 1/(m−1)+2/m² suffices under all-count policies. If both counts are at least two, each orientation contributes at most 2/m before averaging. This verifies each input. Doubles-only fails on a complete group with probability 1/2.

## Evidence and scope

Sol exchange_fail independently obtained the asymptotic constant using product priors and the observed-only construction. The three-class weighted bound and optimal guesses above are lead derivations. Compare [Cheraghchi et al.](https://arxiv.org/pdf/1001.1445) for legality constraints on pooled binary tests. Here observations are named, adaptive and charged per submitted path. The inferred labels are a decision-theoretic limit. They are unsuitable as receipts of actual checks.

Python 3.13.12, python3.13 -B verify.py. All labelled patterns at m=5,6 with orientation and permutation symmetry, exact rational risks and dual response profile checks through 35, 152256 charged under 180000. Manifest a1ea2bf0cfcc4d0cf91e1e8ca646e371c51a80173f8c83714f19f1197ce004ad. No timings or inference estimates. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved edfb7221018d737745f1cac1199df645856f157526145e27503819c57d888435, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Next, implement the full-mask law with explicit scope. Which other restrictions preserve a first-extra-fault certificate?

