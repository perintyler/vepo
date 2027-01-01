# Hard portfolios even with perfectly paired occurrence guards

After verified Round 8 (6759da6ccdb5345f266b923f8425a3c42ddb3d075379be277aa8e36b19272927), strengthen Foundations' result. A fixed source has uniquely named occurrences. A history deletes positions, leaving the observed target. A guard checks that two named source neighbors survived together. A candidate requires two guards on one history. A portfolio hits a history when some candidate is eligible. This is a question about information available to plan an investigation. No authentication of any edit is inferred.

**Theorem.** Universal hit is coNP-complete. Counting hit histories and counting uncovered histories are each #P-complete under polynomial-time Turing reductions. Both results survive all of the following simultaneous restrictions.

* All target tokens are distinct. Partition the target into consecutive runs. The source is obtained by writing each run twice consecutively, keeping run order.
* Each token has exactly two source occurrences and each is usable in an embedding.
* Each guard uses adjacent original positions. Their target projections form a perfect matching of consecutive target positions. Every target token belongs to exactly one guard endpoint, and every guard to exactly one candidate.
* Every candidate is individually feasible.

Thus disjoint guard endpoints carry substantial correlations even when the entire alignment language is a direct product of chains. In a length-q run W, an embedding in WW takes a prefix of c tokens in the first copy then the other q−c tokens from the second, for exactly q+1 choices. Cuts in different runs are independent. Counting the Cartesian product is easy. The obstruction is in the eligibility relation on that product.

## Decision with only adjacent pairs

Use a [three-literal formula](https://www.cs.umd.edu/~gasarch/BLOGPAPERS/Karp.pdf). For each variable make one target run containing a pair of new tokens per literal occurrence, all positive occurrences before all negative ones. Use the first copy's adjacent pair for a positive guard, the second copy's for a negative guard. Write zero for selection from the first copy and one from the second. Every history has nondecreasing bits in this run. An inactive positive guard needs at least one bit equal to one, and an inactive negative guard needs at least one zero. These cannot coexist for one variable. Thus there is a Boolean assignment making every inactive guard's literal true. Conversely a chosen assignment can use a constant bit per variable, one for true, satisfying this rule exactly.

Give each clause two fresh target runs ABC and DEF. Write the source as

    A₀ B₀ C₀ A₁ B₁ C₁ D₀ E₀ F₀ D₁ E₁ F₁

Use selectors (A₀,B₀), (C₁,D₀), (E₁,F₁). Every pair is adjacent in the source. Missing the first forces C₁, missing the last forces D₀, so at least one selector holds. Each can hold alone by taking both runs from the first copy, the first from the second and the second from the first, or both from the second copy, respectively. Couple each selector with its corresponding literal guard to form one candidate.

An uncovered embedding therefore forces at least one inactive literal guard per clause. The single consistent assignment above satisfies the whole formula. Conversely a satisfying assignment chooses an exclusive selector for a true literal in each clause and escapes every candidate. Each candidate individually can be realized by choices on independent variable and clause runs. This proves hardness, and any uncovered embedding is a short certificate for the complement. The preliminary four-token selector shared projected endpoints. Fresh Sol selector_review supplied a variable construction and a six-token version with unique boundary sentinels. Duplicating those boundary tokens within the two runs gives the stated perfect matching.

## Exact counting via a variable number of private pairs

Take a simple graph with n nonisolated vertices. Set aside isolated vertices and multiply by two for each later. Counting independent sets is #P-hard even on bipartite graphs by complementing the [vertex covers of Provan and Ball](https://epubs.siam.org/doi/abs/10.1137/0212053). Fix k≥0. Make one doubled target run per vertex of degree d, containing the following consecutive sequence of token pairs.

1. k guards on second-copy pairs.
2. d guards on first-copy pairs, one for each incident edge.
3. k guards on first-copy pairs.

Each edge couples its two incidence guards in a candidate. For each of the 2kn extra guards, supply a private target run of two tokens whose first-copy guard is its partner in a candidate. Every candidate can hold individually. Here even the graph joining runs by candidates can be bipartite by starting with a bipartite graph and adding leaves.

Count uncovered embeddings. A private run admits three cuts, two if its partner guard is active. Divide by 3^(2kn) to give every active extra guard a factor x=2/3. At each vertex the active incidence guards form a prefix of its ordered edges. Each nonempty proper prefix has exactly two cuts with no extra guard active. The full prefix has total weight

    L = 2(1−x^k)/(1−x)+x^k = 6−5x^k.

Indeed the final k pairs allow zero through k active guards, twice for each count except k, attained once. The first k pairs give a symmetric contribution to the empty prefix, plus one cut splitting the first incidence pair. The empty prefix thus has weight L+1. These expressions hold for k=0 and d=1 as well.

The normalized uncovered count is a polynomial in L of degree at most n. Sum over choices of prefixes that never activate both endpoints of an edge. The coefficient of degree n counts exactly the assignments using only full and empty prefixes, each with leading weight one. Their full vertices form an arbitrary independent set. Interpolate at k=0 through n. All n+1 arguments are distinct. The instance lengths are O(|E|+n²) tokens, and counts, rational arguments and interpolation products have polynomial bit length. Hits give uncovered counts by subtraction from the product of run sizes plus one per run, meaning ∏(q+1). Each count is in #P by guessing the embedding once and checking it. Independent Sol count_review verified the interpolation.

## Checks and next question

Python 3.13.12. From this folder with pipe failure propagation

    python3.13 -B test.py | diff - result
    python3.13 -B strong.py | diff - strong.txt
    python3.13 -B interpolate.py | diff - count.txt

The preliminary overlapping selector passed all eight truth patterns. Direct enumeration of 14,688 embeddings of 14 small formulas found 2,076 uncovered, with satisfiability matching existence and every source position feasible. Independent cut enumeration and aggregation over private choices checked 15,559 prefix assignments across all 75 labeled simple graphs on one through four vertices. Interpolation matched direct independent-set enumeration. No probabilistic assumption on histories. The next issue is tractability when few obligations cross a source cut or when many pending obligations have correlated residual effects.

Algebra c20f08c8dfcc2d7edcc1a14727fd0154d197b56f7a20673ef44e4a26bf4898c4 after unrelated native implementation from 1e41e54fc834442af5287009e2794b5e48f05b159c94cf08c3e6309ac9905f36. Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6. No Slot changes or native test claims in this study. Inference costs unknown.

Evidence manifest SHA-256 ccc26f50d6936152fe92d1592e8bd27231765b28a887900d7ddbf25a9c2664d7.
