# The partition price also controls correlated evidence

On each counter's reporters, every pair has a finite random comparison. Comparisons compose in the following sense. On any triple, any two comparisons determine the third. A package reveals every internal comparison on each counter. Dependence within and across counters is arbitrary. Let H(P) be the joint Shannon entropy of those revelations, optionally conditional on the same side information throughout.

**Theorem.** Nonnegative weights x_P satisfy H(S)≤Σ x_P H(P) for every such distribution iff for each counter and partition π of its reporters,

    Σ_P x_P max(0,number of parts met by P−1) ≥ |π|−1.

Consequently the exact worst ratio of total evidence entropy to best package entropy per unit cost is the F79 LP price. Finite comparison alphabets may grow. No linear model, uniform prior or independent counter assumption is needed.

## A domination lemma

For finite ground set R let f be nonnegative and monotone with f(∅)=f(singleton)=0. Assume f(U)+f(V)≥f(U∪V)+f(U∩V) whenever U and V intersect. There is a nonnegative combination of partition scores b_π(P)=max(0,parts touched−1) that is at most f(P) everywhere and equals f(R) on the full set. The partitions form a chain under coarsening.

For |R|≤1 there is nothing to show. Take the minimum α of f(T)/(|T|−1) over |T|≥2 and a minimizer T. Subtract α times the discrete partition score. The residual g is nonnegative and retains intersecting submodularity, since the subtracted score is modular on intersecting pairs. It can lose monotonicity. Restore it by h(U)=min_{V⊇U}g(V). This stays intersecting submodular by applying the inequality to two minimizing supersets. It is zero on singletons and on T, agrees with g at R and lies below g. Therefore h(U∪T)=h(U) whenever U meets T, by monotonicity and intersecting submodularity. Contract T into one element, apply induction to h on unions of resulting parts, and lift the partitions back to R. Adding back the discrete term proves the lemma.

## Application

Order the counters. On each counter take f(U) to be the entropy of comparisons inside U conditional on the side information and all preceding counters on their full reporter sets. If U and V meet, the comparison collections on U and V determine those on their union by using a common reporter. They share the comparisons on their intersection. The conditional entropy chain rule therefore gives intersecting submodularity. Applying the lemma and the partition constraints bounds each f(R) by its weighted package values. Summing gives the stated inequality, since replacing conditioning on all preceding comparisons by only preceding package comparisons can only increase entropy.

For necessity give each part of a partition one independent fair bit, use the same bit at all its reporters and reveal pairwise XORs. A nonempty package meeting t parts gets exactly t−1 bits. Use constants on every other counter. The scaled dual of F79 is realized by concatenating independent copies of these comparisons in one finite alphabet per counter. Thus even one vector-valued counter per reporter set can realize the LP extremum. F79's scalar rank restriction is different.

This is related to [Madiman, Marcus and Tetali on partition-determined functions](https://tetali.math.gatech.edu/PUBLIS/MMT.pdf) and the [principal sequence of partitions in information clustering](https://arxiv.org/pdf/1701.04926). Here comparisons compose on intersecting sets, while no assumption of independence is imposed on an underlying source. The domination lemma and this transfer are stated without claiming priority.

## Consequences and failure for a target

F78's package-density greedy analysis now applies to maximizing joint entropy in a fixed nonadaptive batch, given an entropy oracle. Use H(P | selected package revelations) in the displayed inequality. This also holds within each particular realized history of positive probability. It compares against a fixed optimal set in that conditional distribution. It does not directly compare against adaptive decisions with different future histories.

For mutual information about a specific target the guarantee can collapse completely. Take three reporters at values 0,X,Y with X,Y independent uniform modulo three. Differences compose. Every single pair is independent of the target X+Y modulo three, yet the two comparisons to zero suffice to determine it. The two packages consisting of those pairs with unit weights satisfy every partition constraint. Sol entropy_challenge gave a binary two-package example and an alternative proof on the partition lattice with a correction concerning modularity. The proof here avoids general rank subtraction on that lattice.

## Evidence

Python 3.13.12, seed 80, python3.13 -B verify.py. Verified exact domination and full-set equality on 60 generated rational examples (binary affine ranks and line diameters). Checked 15 finite empirical joint distributions of two correlated counters on 24 equiprobable worlds, including conditioning on the first, with tolerance 10⁻⁹. The target example gave log₂3 bits jointly and zero from each individual pair up to 10⁻¹². Charged 45522 structural units under 120000 plus unused 65000 reserve. Manifest a992636da77ca114a12ed1a2b08fe1183401a3b9694ac63ae0e2b97f001e8ad6. No source change, timing or inference estimate. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 7e0f059064c524195011f10cbef00cbbd1d5a4321231bc38daf29e06caeee52a, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

How large can the value of feedback be for total evidence entropy, even with no missing counters?
