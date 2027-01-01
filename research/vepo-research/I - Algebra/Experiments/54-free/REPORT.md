# Independent stages from a correlated trace family

A finite nonempty menu X of finite words over a finite alphabet guarantees a demand w when w is a subsequence of every x in X. Let G(X) be all such demands, a finite nonempty downward closed language. Extra events are allowed. Exact trace identity, alternative multiplicity, error order, shared choices, adjacency and availability are outside this observer.

## Substitution and a known free monoid

Alternative union maps to intersection. Independent concatenation maps to concatenation. For G(XY)=G(X)G(Y), greedily match as long a prefix as possible in each x and take the minimum progress. That prefix is guaranteed. For a minimizing x, every y must supply the remaining suffix since splitting earlier can only require more from y. The converse follows by concatenating two witnesses. Thus equality of guarantees exactly characterizes interchangeability inside expressions of independent concatenations and unions with these final tests. Necessity already holds for the identity context.

Every finite nonempty downset D is realizable. For each minimal absent demand z of length at most 1+max length m, make a word avoiding z that contains every shorter-or-equal-length member of D. In position j's block repeat the alphabet without z_j m times, then emit z_j except at the last block. Greedy matching fails only at the final required letter, so z is absent. Any word of length ≤m avoiding z embeds by splitting around its greedy matches of z. This finite menu has guarantee D. Over an empty alphabet use the empty trace.

A downset is determined by its maximal words, and these antichains multiply by concatenation. If ab embeds in cd for two products of the same antichains, then either a embeds in c or b embeds in d. Equality of that pair forces equality of the other by cancellation of the full matched boundary. Thus our monoid is free by [Kabil, Pouzet and Rosenberg, Theorem 2](https://arxiv.org/pdf/1705.09750). We rediscovered this fact. The application here needs constructive splitting of the original correlated inputs.

Here is a short alternative proof for finite downsets. Height is maximum length and adds. Right cancellation even reflects inclusion by appending a longest word of the common right factor. A different split cannot use more symbols from the suffix than this, and downsets contain prefixes. Left cancellation is symmetric. In AB=CD assume height A≤height C. Appending a longest B proves A⊆C. Let E contain the u with A u⊆C. For c in C append a longest d of D and split cd in AB. If the split falls at or after the end of c, then c belongs to A. Otherwise c=a u with a in A and u d in B. For every a' in A, a' u d belongs to CD, forcing a' u in C by length. Hence C=A E and by cancellation B=E D. Factoring by decreasing height terminates. Two first irreducibles must agree by this comparison, proving uniqueness.

## Lift every factorization

Suppose G(X)=AB. In each x independently take the latest greedy finish over a in A. A maximizing a is attained. Since every a b must embed, the suffix after that finish supports every b in B. Valid cuts therefore include a whole interval from this position through the latest cut supporting all B.

Pick any such cut in each x. Let P and Q be the resulting prefix and suffix menus. The product includes every original output, potentially adding many spurious recombinations. Its guarantees satisfy

    AB ⊆ G(P)G(Q) = G(PQ) ⊆ G(X) = AB.

Since G(P) contains A and G(Q) contains B, cancellation by longest words gives both equalities separately. Thus **every semantic boundary can be realized as independent physical cuts**, with no original trace duplicated. Sol lifting_review independently proved these intervals and the longest-word argument. Iterate at the remaining factors.

For nonnegative per-token costs summed over explicitly listed alternatives, the global optimum among arbitrary independent serial menus with a given guarantee is the sum of separate optimum costs for its irreducible factors. Any staged solution can be split without increasing cost, removing duplicates and supersequences. Conversely concatenate independent optima. This does not compute the minimum flat realization of an irreducible. A charge per stage or a shared cache of paid traces changes the argument. For example splitting the one-word menu aa duplicates a fixed setup cost. One shared preverified a can instead serve twice.

## Raw inputs can be hard

Testing if adding just one more trace preserves G is coNP-complete for variable alphabets. A violating demand has length bounded by the shortest original trace. Put vertices in ascending order in one trace. For each forbidden pair i<j add an ascending list omitting i followed by an ascending list omitting j. Each increasing subsequence missing at least one endpoint survives. Both in order cannot survive. The guarantee language is thus the increasing encodings of graph cliques with forbidden nonedges. Add k−1 repeated copies of the reverse vertex list. Precisely the increasing words of length at most k−1 embed there. This reduces the complement of [Clique](https://doi.org/10.1007/978-1-4684-2001-2_9) with 1≤k≤n. Bounded number of original traces permits polynomial cursor products instead.

## Checks

At 13913b00c2c9492037253187c1b8052daef1c332a374f0800da8b74766980f1c, Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6. Run python3.13 -B free.py here and compare test.txt. 14,400 product tests, 575 menus of up to three distinct binary traces through length three and 2,572 cut tuples. Earlier cuts and duplicate removal alone reduced 3,604 to 2,404 token occurrences. Realization checked for 127 nonempty generating subsets including repeated downsets. Clique equivalence checked at 5,405 thresholds through five vertices. No speed claims. Next avoid materializing the downset and compute every boundary from a sparse automaton.

Evidence manifest SHA-256 86edc6057d3b95b70357fd227eef5e4eaed05f5493d4576b8f0605802d938bf8.
