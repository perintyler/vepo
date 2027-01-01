# Neighborhood diversity and partial verification

Saved 6339210f3831f003e4fd45d176680a014b99f4c9b89aca1a7d691f149ea69025, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 4e605012ac1be251f04ff004e548d8043a06aea6beca70d2759b0220405c271e.

For any k,D≥1, independent full-support vertex inputs and sufficiently small ε, the worst-case number of full iid training histories for a known conflict graph with VC dimension of open neighborhoods ≤D is

    Θ(k D log(2k)/ε²).

We omit k vertices in advance and require regret ≤ε in the probability of exact certification, with confidence .9. Take the worst case over n≥2k. F311 proves the upper bound. For k=1 use F309. For D<8 use F310 on a matching. This result is consistent with the [k-fold union complexity of Eisenstat and Angluin](https://www.davideisenstat.com/cv/EisenstatA07.pdf). The lower bound needs a graph, a product law and resistance to arbitrary alternative omissions. A union shattering example alone supplies none of these statistical guarantees.

## A graph storing hidden strings in rare activation probabilities

Let k≥2 and d=floor(D/8)≥1. In each of k disjoint blocks put a candidate clique indexed by all length-d strings over k symbols. Add k marker cliques, one per symbol, each with 4d vertices including d labeled by coordinates. Connect each candidate x to marker j of clique x_j for every j.

A shattered set lies in a single block since no neighborhood can meet two. On t candidate vertices the number of traces is ≤(d+1)t+3. Candidate neighborhoods give complements of singletons or the whole set, and for each coordinate there are at most t distinct nonempty value classes. Thus t≤4d+1. On s>d+2 marker vertices shattering would require a marker seeing all of them since candidates have only d marker neighbors. Then they all lie in one clique and a trace omitting just two is impossible. Hence VC dimension ≤5d+3≤8d.

Choose a hidden string h per block, independently by concatenating uniform independent permutations of all k symbols and an injective prefix for the remainder. Its counts t_a differ by at most one. Use u=1/(16kd) and δ=8192ε≤1/2. Every marker has odds u except the d neighbors of the hidden candidate with odds (1−δ)u. For now sample all candidates as zero, testing every completion. At the end give them common positive probability with total ≤δ/(10000kd).

## Robustness against every omission set

Write P for no-edge probability, Q(U) and R(U) for this probability with omissions forced respectively off and on. Risk equals Q−R, and Q≥P with equality for omissions of only candidates. By a union bound P≥1−k² binom(4d,2)u²≥31/32. Omitting all k hidden candidates H gives R(H)≥P−kdu> .9 by additionally forbidding their neighbors. Omitting any edge makes R=0. Assume henceforth U is independent.

Use a common denominator equal to the product over all markers of one plus their odds. For a single omitted candidate x in a block, R's numerator has one factor per symbol a,

    A−u n_a−δu(t_a−m_a),       A=1+4du,

where n_a counts appearances in x and m_a counts matching positions with symbol a. Indeed only zero or one active marker per clique is permitted, and neighbors must be off. The product without the mismatch term is maximized by balanced counts by pairwise smoothing, so H attains that maximum. Every mismatch decreases log numerator by at least δu/A. Sol string312 identified the necessity of balance. If d=2, at zero tilt candidate (1,2) beats hidden (1,1) by u² in numerator and continues to beat it for small positive tilt.

To price omitted markers, compare U with C formed by removing its b omitted markers and inserting hidden candidates in the b blocks lacking a candidate omission. In each clique hit by a marker omission, U contributes 1 plus that marker's odds, at most 1+u. C contributes at least 1+(4−1−δ)du≥1+2.5du. Thus log gain is at least 1.5du/A per hit clique. On all other cliques combined adding the b candidates loses at most bdu in log numerator because each removes at most d terms of size u from factors remaining ≥1. Since A≤1.25 the total gain is at least .2bdu.

Decode the candidate omissions and use a fixed arbitrary string for each missing block. For t total symbol errors this gives log(R(H)/R(U))≥.4δut, using at most bd errors in missing blocks. Since .4δut≤1, the drop in R is at least .9·.2δut by 1−exp(−x)≥x/2 on [0,1]. The lower bound for Q, the adjacent case and coupling after perturbing the candidates give regret ≥δt/(128kd) for t>0. Thus ε-regret requires at most kd/64 errors.

## Information

Each block's support has size ≥k^(d/2). Pairing extremal factors gives k!≥k^(k/2) and the largest r factors have at least the full geometric mean. Under the reference with all marker odds u, the probability of decoding to kd/64 errors is at most

    exp(kd H(1/64)) k^(kd/64−kd/2),

by counting strings in a Hamming ball. The negative logarithm is Ω(kd log k) and at least .50 for k≥2,d≥1. The KL cost per row to reference is ≤kd uδ² by the Bernoulli χ² bound of F305. Apply binary data processing as in F304 to conclude.

## Checks

Python3.13 -B offline.py in this folder reproduces first.txt. For (k,d) in {(2,1),(2,2),(3,1),(3,2)} compared every size-k omission set against one representative balanced hidden tuple at δ=1/2 and 1/4096, using exact rational marker factors and the adjacent-edge bound. VC enumeration on the three smaller blocks found dimensions 2,3,2. Twelve better omission sets beat the unbalanced control at (2,2) and 1/4096, preserved in BALANCE.md and first.txt. The candidate perturbation and the case of repeated full permutations are analytic. Sol string312 also verified the touched-clique correction and the entropy bound. First pass 354922 units, reserve one further replay under 1700000. Inference unknown. Next exploit F311's pilot lemma as an algorithm before attempting exhaustive optimization.
