# A universal entropy estimate for transaction-local reports

Saved ed18fa0a1505264445eac3783d4698d18a47120b63fdae2e2b832645bc480744, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 03257233aca35960c11d1a9d6572e2eeb8e263828e019ca692291aed0bb9b65b. Let P be a uniform partition of n=dm sites into d-sets. For every possible d-set e preassign arbitrary labels f_i(e) from a fixed alphabet of size a to its members. Each site reports its label for its actual group. For fixed d,a, uniformly in these functions,

    0 ≤ Σ_i H(Y_i) − H(Y) ≤ O_(d,a)(√n).

This order is attained even by binary reports on pairs. If each group instead must be rainbow on d lanes, every local rule has H(Y) ≥ n(d−1)/(d ln 2)−o(n) bits, strictly above F436's advice rate. The theorem assumes one fixed design, with arbitrary knowledge of site identities, and no dependence of a group's choice on other realized groups. Condition on any independent public seed.

## Locality theorem

Use natural logarithms in the proof. Reveal the true blocks in random order. Since Y is determined by them, its entropy equals the sum over steps of I(E;Y | history), where E is the next block. With k blocks remaining, the next block is uniform among d-subsets of remaining sites. For each possible E=e, the conditional law of Y given the history and e is supported on Y_e=f(e). Relative entropy to the law given only the history is at least minus the log of the probability of that event under the latter law. Average first over histories given E=e and apply Jensen. Thus the step contributes at least the average over uniform e of −log A_e, with A_e computed as follows.

Choose a uniform dk-site set containing e, and partition that set uniformly into d-sets. A_e is the probability this simulated partition gives the specified reports on e. Indeed the remaining set conditioned on e being next is uniform containing e, while the probability inside the logarithm uses an unconditional continuation on that set. Write p_i=Pr(Y_i=f_i(e)) for i in e, using the original n-site marginal. All are positive.

Classify the d distinguished sites according to which share simulated blocks. Let B be the s distinguished sites in nonsingleton classes. A fixed such pattern has probability O_d(k^−ceil(s/2)) for s≥2. Place distinguished sites into random slots of k boxes of capacity d. Each required coincidence after a class's first member costs O_d(1/k) for sufficiently large k, and there are at least ceil(s/2) coincidences. Enlarge constants for bounded k. For the all-singleton pattern use probability at most one.

After averaging over the remaining set, conditional on the pattern, partners of the singleton classes form uniform disjoint (d−1)-subsets outside e by permutation symmetry. Their joint law is independent uniform partner sets for each corresponding site from the full n labels excluding itself, conditioned on avoiding the other distinguished sites and each other. This conditioning event has probability ≥1−O_d(1/n). Ignore demands on B. Thus, writing p_min for the least p_i and w=1/(√k p_min),

    A_e / ∏ p_i ≤ (1+O_d(1/n))(1+C_d Σ_{s=2}^d w^s)
                ≤ (1+O_d(1/n))(1+C'_d w²)^d.

For the last inequality consider w≤1 and w≥1 separately. The logarithmic penalty is bounded by O_d(1/n) plus d times the sum over i in e of log(1+C'_d/(k p_i²)). For uniform e containing i, its assigned label has exactly the site marginal. Consequently the expected contribution per site drawn is O_(d,a)(1/√k), since u log(1+C'_d/u²) is bounded for u>0, taking u=√k p and summing over a labels. The main term averaged over e is (d/n)Σ H(Y_i). Summing over k proves the bound. This relative-entropy argument uses random edge exposure related to [entropy bounds for hypergraph matchings](https://arxiv.org/pdf/2506.17652), with a separate comparison law on the distinguished sites.

For sharpness let n=t² for even t and mark each endpoint of a pair if both lie in the same one of t equal buckets. Marginal mark probability is 1/(t+1). The number marked per bucket is surely even. Under independent marginals this event in all buckets has probability ((1+(1−2/(t+1))^t)/2)^t, exponentially small in t. Relative entropy to the product is Ω(√n).

## Consequence for independent placement

Fix one color c and sort its site probabilities in decreasing order. Their first l sum to at most m times the probability a uniform d-set meets the first l sites, since a group assigns c only once. Always choosing the earliest member for c attains every bound. Its vector has entries binom(n−i,d−1)/binom(n−1,d−1) for i starting at one. Thus it majorizes the color column of every selector. By concavity of −p ln p, summing over d colors and taking Riemann limits gives marginal entropy per site at least d times the integral of −x^(d−1) ln(x^(d−1)), equal to (d−1)/d nats. The locality theorem transfers this to joint entropy. The bound exceeds ln d−ln(d!)/d since ln(d!) exceeds the integral of ln x from 1 to d. At d=2 the transitive order attains the bound.

Sol locality437 gave an independent finite linear surplus. Randomly group true transactions into l=floor(m/2) labeled pairs with one labeled singleton if needed, and reveal the grouped site sets G. H(G|P)=log2(m!/2^l) and H(G|Y)≤d H(G|P). Conditional on G each pair of groups has N=binom(2d,d)/2 equiprobable partitions. At least two colorings occur because any candidate coloring can be violated by putting same-color sites together. Any two balanced colorings have a common transversal partition by alternating the cycles of their 2-regular bipartite class multigraph. Thus one output misses at least one of its 2^(d−1) possible partitions. The average local conditional entropy is at most d−1−δ bits, δ=log2(2^(d−1)/(2^(d−1)−1))/N. Local choices factor given G. Expanding H(P,G|Y) both ways yields H(P|Y)≤(d−1)log2(m!)−lδ.

## Evidence

Python3.13.12 -B offline.py reproduces first.txt. All 32768 pair selectors on six sites gave minimum joint entropy 2.07291 bits attained by rank, versus 1.32193 counting bound. Seed 437, 48 selectors per larger case including rank, met the finite floor. At 4096 sites the binary parity example certified 52.28 bits of total correlation. 1154812 charged units including replay. Inference unknown. Next ask whether the marginal majorization bound is simultaneously attainable for all colors.
