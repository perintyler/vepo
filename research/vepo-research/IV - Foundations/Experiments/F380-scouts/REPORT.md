# What evidence is worth before the first allocation

Saved 7ecf843dc7e93673e915b732af7d8a3d3eaaa37cf0035a47b61cc422f90faa20, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 57a9fb9c131ded97449b8ee4f0422471371d6b2a02c58fcebeb549548226ea0f. F379 ternary common cause, n first probes then floor(ny). Let y lie strictly inside a plateau serving k=1 or 2 of the three regimes. Allow an independent diagnostic signal about the regime before allocation. It consumes a separate resource.

**Theorem.** Optimal joint success differs from expected sum of the k largest posterior probabilities by at most exp(−Ω(n)), uniformly over diagnostic channels. Revealing the regime after the first allocation instead gives only k/3 up to such an error. Thus diagnostics are valued by the particular decision permitted by worker supply.

Indeed choose an even first split among the k posterior leaders and complete their misses with slack. Conversely for every first allocation at least 3−k regimes have demand above capacity by a fixed linear margin, by the mean bound of F379. Their conditional success is exponentially small even if revealed after allocation. Neither concentration bound uses a lower bound on the posterior.

## Ranking reversal

The signal returning the true label with probability .8 and either other with .1 carries about .663 bits and yields .8 or .9 success on the two plateaus. A signal returning a uniformly chosen false label carries only .585 bits but yields .5 or 1. Thus the more informative signal by mutual information can be worse with more workers.

## Repeated scouting

For L independent draws of the first channel, write E_k(L) for optimal posterior list failure. Then

    E_1(L) = Θ((.1 + 2√.08)^L / √L),
    E_2(L) = Θ(.6^L / L).

This gives the joint failure asymptotics up to constants for L growing sublinearly in n. Sol scouts380 found both exponential rates via relative entropy. For the sharper factors, at any word sort the three likelihoods low to high. Top-one error is proportional to the sum of the two smaller ones, within factor two of the sum of all pairwise minima. Each pairwise minimum equals its geometric mean times 8 to the negative half absolute count difference. Normalizing the geometric mean gives iid probabilities proportional to (√.08,√.08,.1) in appropriate order, with multiplier (.1+2√.08)^L. Conditional on the number of draws hitting the pair, the split is fair binomial. That number is linear except with exponentially small probability. By central binomial estimates a difference of zero or one has probability Θ(1/√L), and no atom is larger in order. Summing the geometric penalty proves the first formula.

Top-two error is one third of the sum of the minimum likelihood. Normalizing the three-way geometric mean gives uniform draws, multiplier .6^L, and penalty 8^(minimum count−L/3). The most balanced triple of counts has probability Θ(1/L) by Stirling, dominates every individual count type and has penalty bounded below. The number of count triples at any given distance of the minimum from L/3 grows at most quadratically with that distance, dominated by the geometric penalty. This gives the second estimate. Compare the type-based approach in [generalized list decoding](https://drops.dagstuhl.de/storage/00lipics/lipics-vol151-itcs2020/LIPIcs.ITCS.2020.51/LIPIcs.ITCS.2020.51.pdf). Here worker capacity determines the decision list.

Python3.13.12 -B offline.py reproduces first.txt. Exact count sums through 512 draws, with rounded scaled output. No convergence of lattice prefactors assumed. 352634 units including replay. Inference unknown. Next let scouting scale linearly so diagnostic errors and scheduling failures interact at the same exponential order.
