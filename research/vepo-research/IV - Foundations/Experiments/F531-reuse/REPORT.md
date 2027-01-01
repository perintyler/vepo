# How many sufficient dependency records should an incremental check retain?

Saved 6eefac09514e9cb968959b1a07c4f619721d382a69c93b0c411ff794a1ee0e42, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 24ca75d4a8d295215ba901626bf719431219ba54d692772ab9463b5f514ecbd0.

Suppose any modification whose changed sites contain no edge of a known graph G preserves a baseline result. With a hazard pair present no preservation is promised. Require universal soundness even outside the coverage workload. A record demands equality with baseline on a fixed set of sites. Hence it is valid exactly when its complement I is independent, and accepts all changes inside I. The cache must accept every safe change of size ≤k, 1≤k≤n. Use nondecreasing positive record price c(n−|I|), such as one or a penalty for expensive checks. The guarantee is conditional on a correct hazard graph. It says nothing about extracting that graph from an arbitrary program.

## Theorem and position

Allow fractions of records covering every required change with total incident weight ≥1. Across all graphs on n sites the largest minimum fractional price is

    max_{1≤r≤k} c(n−r) floor(n/r)^{r−b} ceil(n/r)^b,   b=n mod r.

Disjoint balanced cliques attain it even integrally. The universal integral maximum lies between this expression and (1+ln ∑_{j=0}^k binom(n,j)) times it by greedy set cover. For unit price and a budget linear in n this determines the exponential rate. It need not give an exact integer answer for an individual graph.

In the complement this is covering cliques by cliques. [Balogh et al.](https://arxiv.org/pdf/2412.05522) develop the fractional symmetrization method for fixed-size demands, and [the large-graph result](https://arxiv.org/pdf/2608.25233) treats the unit integer fixed-size conjecture for sufficiently large graphs at each fixed size. Here include smaller nonextendable changes and prices increasing with the length of the equality list. This is a transfer and variant of the symmetrization argument. No priority claim.

## Proof

In the complement maximize total nonnegative dual weight on demand cliques of size ≤k. The weight of all subdemands inside any clique I is bounded by c(n−|I|). Choose an optimal graph maximizing the sum of squared false-twin class sizes (identical open neighborhoods). Average dual weights over permutations within classes. If two classes have no edges between them then no clique meets both or contains two members of either. Clone the class of higher per-vertex incident weight in place of the other, copying weights of cliques involving a replaced vertex. Every affected constraint is the copy of one with the same size. The objective weakly increases and no unrelated class splits. The two classes merge, contradicting maximality. Sol independently gave this argument for unit price.

Thus a complete multipartite complement suffices. With r parts a uniform maximal transversal contains every given demand with probability at least the reciprocal of the product of the largest min(r,k) part sizes. Scale to get that product in fractional records at unit record cost c(n−r). At r≤k each full transversal is a demand requiring its own record, so equality holds. At r>k retain the largest k parts, distribute remaining vertices among them and use monotonicity of c. Balancing maximizes each product. Greedy rounding follows by charging each newly covered demand the price per new demand. On any one possible record the charges sum to at most its price times the harmonic number of the number covered, giving a feasible scaled dual.

## Check

Python3.13.12 -B offline.py reproduces first.txt. Presummed 143040 units per pass, 286080 with replay. All 1024 labeled graphs on five sites by 34 orbit representatives, enumerating subfamilies of maximal independent sets. At unit price the maxima for k from one to five are 5,6,6,6,6. At c(l)=2^l all five maxima are 80, reached by the complete hazard graph with singleton allowances. The empty graph needs one record testing nothing. Inference unknown. Next compare a list of alternative records with a shared decision procedure under independent and batched edits.
