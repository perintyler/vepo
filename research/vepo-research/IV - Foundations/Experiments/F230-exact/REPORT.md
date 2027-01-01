# Exact concurrency, full histories and arbitrary saved states

Use F229's precedence and deterministic local verification model on n changes. Width w is now exact. Put d=n−w. A history covers all prefixes of one legal linear extension. A direct probe can choose any one reachable state, namely one ideal. The verifier depends arbitrarily on the applied subset of its scope. For each access model ask for the worst over all such projects of the minimum number of probes covering all feasible patterns on ≤k elements. The all-pass indistinguishability argument makes the bounds valid for adaptive zero-error verification. A history can test up to n+1 states. These columns count different units.

## Theorem

For d≤w the entries give orders up to absolute constants. Write L=ln(1+w), l=ln(1+L), and F(z)=z ln(1+w/z) with F(0)=0.

| Scope k | Complete histories | Direct states |
|---|---|---|
| 2 | 1+d | 1+d+L |
| 3 | 1+min(w,d²)+l | 1+min(w,d²)+L+F(d) |
| 4 | 1+d²+min(w,d³)+L | 1+d²+min(w,d³)+L+F(d²) |

For d≥w and any fixed k≥2, s=min(w,floor(k/2)), the answers are Θ_k(w n^(s−1)) histories and Θ_k(n^s) direct states. The two descriptions agree up to constants on their common boundary.

In particular when w=exp(Θ(d²)), increasing scope from three to four raises the direct-state cost from order d³ to d⁴, even though the antichain alone costs order d² in both cases. The logarithm in the direct bounds multiplies the number of incompatible settings in some regimes. Width alone is insufficient.

## Ingredients

Fix a maximum antichain X and let D be the d remaining changes. In a pattern call required positions positive and forbidden positions negative. An outside assignment (A,B) with A,B⊆D is feasible if ↓A∩B is empty. Then F=X∩↓A is forced positive and G=X∩↑B forced negative. Every subset of Y=X∖(F∪G) is simultaneously available. Indeed start with

    I = ↓A ∪ (↓Y ∖ Y).

This is an ideal disjoint from B, has intersection F with X and permits adding Y in any order. Any chain of these cuts lifts to a full history. This is a structural use of antichains. Constraints outside X can force particular members in or out but cannot impose new order within the remaining set.

For h positions to be tested inside an unconstrained antichain of size w, the direct cost is O(1) for h≤1 and Θ_h(1+L) for fixed h≥2. Random independent subsets and a union bound give the upper, since each assignment has probability at least 2^(−h). Pair separation requires distinct binary columns. For histories, h≤2 takes at most two opposite orders. At h=3 the cost is Θ(1+l). This is related to [suitable permutations](https://citeseerx.ist.psu.edu/document?doi=334410d22222513225f74f960ae9aad39082422a&repid=rep1&type=pdf). Here is a direct proof.

Label elements by distinct binary strings of length ceil(log₂ w). Compare lexicographically with independent choices of preferred bit at each position. To put one designated string first among three, only its two first differences from the others matter. If they coincide the preferred values are consistent. A family realizing all bit settings on two positions suffices, including reversed orders. Use the two constant preference strings, then each bit of the position number and its complement. This costs O(1+l). Conversely repeatedly restrict the previously ordered list to a monotone subsequence in each additional order. A list of length m has such a subsequence of length at least √m since lengths of longest increasing and decreasing subsequences ending at each position give distinct pairs. Three surviving elements leave their middle element unable to go first. Thus h=3 costs Ω(l).

At h=4 the history cost is Θ(1+L). The direct upper suffices. Orient each of floor(w/2) disjoint pairs by its relative order in every history. No two pairs can share a vector of orientations, because a cut may request the first member of one pair and the second member of the other before their respective partners. This is a directed requirement related to [separation dimension](https://people.maths.ox.ac.uk/~scott/Papers/sepdimension.pdf). All antichain lower bounds apply by projection to X.

## Upper bounds near full width

Use O_k(1+d^floor(k/2)) states for patterns wholly in D, by generating the ideal of a smaller positive side or complement of the upset of a smaller negative side. If only one position lies in X, mixed signs on D leave a pure D side of size at most k−2, so O(1+d^(k−2)) states suffice for those. With all signs on D equal, cover by enumerating either their subsets or the exceptional X position with the opposite sign. This costs O(1+min(w,d^(k−1))). Trivial one-sign patterns use the empty or complete state. Any direct state is available on a history.

For at least two positions in X, enumerate the signed outside positions and use the interval above. For histories this costs O(1) for k=2, O(1+d+l) for k=3 and O(1+d²+d(1+l)+L) for k=4. Absorb d l into O(d²+1+L). This gives all history bounds.

For direct probes at k=2 only the pure inside case remains. At k=3 with two inside positions and one outside, either enumerate the signed outsiders and use the free interval or generate the ideal or dual ideal of the lone opposite-sign inside element. For same-sign inside elements one state per fixed outsider and sign choice suffices. Thus this portion costs O(1+d+min(w,d(1+L))). If w≤d² use w, and otherwise ln(1+w)=O(1+ln(1+w/d)). This gives the claimed row.

At k=4 one outside position costs O(1+d(1+L)), absorbed by 1+d²+F(d²)+L. With two inside and two outside positions, same signs inside require just one extremal cut per outside assignment. With opposite signs inside and the outside signs equal use either a single exceptional inside position or the O(d²) outside assignments with free pair separation. This costs O(1+min(w,d²(1+L))). For w≤d³ use w and otherwise L=O(1+ln(1+w/d²)). The only outstanding case has both pairs mixed.

### Mixed pairs and complete rectangles

Construct a bipartite graph with two copies of D and edge (a,b) when including a and excluding b is feasible. Partition edges into rectangles A×B with total side size O(1+d²/ln(2+d)). This classical adjacency grouping is related to [biclique partition bounds](https://www.combinatorics.org/ojs/index.php/eljc/article/download/v21i1p19/pdf/). Split rows into blocks of size t=max(1,floor((log₂ d)/2)) for d≥1. In each block group columns by their exact neighborhood in the block, discarding the empty neighborhood. Total side size per block is ≤d+t2^t.

Within one rectangle let P=X∩↓A and N=X∩↑B. They are disjoint by transitivity. Consider a feasible demand +a,−b,+x,−y with (a,b) in the rectangle and x,y in X.

* If x∉N, use the row interval including a and excluding all B. This remains feasible with +x,−y. A pair cover of its free elements suffices.
* If y∉P, use the column interval including all A and excluding b, again with a free pair cover.
* Otherwise x∈N and y∈P. For this edge use the interval with just +a,−b and insert exactly the members of N that are free. It satisfies all such feasible demands simultaneously.

The last case costs one per edge, and the rest cost O(1+L) per side incidence. Total O(1+d²+d² L/ln(2+d)) is absorbed by the table, splitting at w=d³. This avoids the spurious extra logarithm from paying a pair cover on every edge when w is polynomial in d.

## Exact-width lower constructions

Each term may use its own project, since a maximum of finitely many lower bounds controls their sum up to a constant. For bounded d the pure antichain suffices. Otherwise take m=floor(d/4) special outside elements, mutually unrelated and above selected leaves of an antichain of size w. Give each special element a distinct private predecessor among those leaves. Put the remaining d−m outside changes in one chain below everything. The width is exactly w by matching special elements to their private predecessors. There remain at least 3w/4 leaves for the following constructions.

For j=k−1 choose as many distinct j-subsets S of the special changes as fit on these leaves, one leaf x_S per subset. Put x_S below precisely the special elements outside S. A demand including S and excluding x_S forces the projection to the special elements to equal S exactly. These projections are mutually incomparable, so both access models cost Ω(min(w,d^(k−1))). At k=4 one also needs Ω(d²) in the worst case. Use two disjoint groups of standard examples from F229, one layer with floor(d/4) labels in each. Their widths add to at most w. Add isolated elements to bring width to w, then a chain below everything to reach n. The joint incompatible patterns give the required quadratic count.

For direct probes let j=k−2 for k=3,4. When w is at least a sufficiently large constant times d^j, create a group of Θ(w/d^j) leaves for each j-subset S, with the same outside relations as x_S. For each ordered pair of distinct leaves in this group require the first present and the second absent while including S. All these demands are feasible, and only states with special projection exactly S can serve. Distinct binary columns within each group therefore cost Ω(log(w/d^j)) states per S. These disjoint requirements yield Ω(F(d^j)). If w is smaller, F(d^j)≤w=O(d^j), already paid by the preceding constructions. Sol antichain230 gave a separate chain-level argument exhibiting a multiplicative d log w term with four literals.

## Width at most half the change count

The upper history bound is F229. Its lower construction can spend at most d changes on the layered components using L=floor(d/(2s t)) layers of width t=max(1,floor(w/(2s))) in each of s groups. Add w−st isolated changes, then a chain below all to reach n. This preserves every hard projection and gives width exactly w. If L=0 then w and d are bounded in terms of k. For direct access the upper is obtained from the smaller side of each pattern by retaining only its extremal generators, at most s. For a lower bound use s disjoint long chains, distributing the d excess changes evenly over them after reserving one point per chain, plus w−s isolates. Every vector of chain cuts can be specified with ≤2s literals. There are Ω_k(n^s) such states.

## Checks and scope

Python 3.13 -B cuts.py checks the free antichain intervals and mixed rectangle coverage over all maximum antichains of all naturally numbered orders through five points having width at least half, and thirty seeded larger ordered examples with a designated antichain. hard.py checks binary preference histories on all triples through width thirty, the forced special projections through m=9 and the numerical rectangle estimate through d=3999. Counts 66479+137399 guarded structural cases excluding local loops. Inference unknown.

Saved 980f19b83994270fed054fd7d96e8a8ef09516be88a5c43d60874ffee3c410d7, base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest 3bf27174f4a5f225549a16d57bee3de7c8b7505ba8025ae8658d4bb9d9188dff. These are combinatorial costs for arbitrary deterministic scope-local verifiers, without a measured throughput or absolute priority claim.

Next compile an auditable finite plan for actual Vepo sources. Require a witness state or replay prefix for every requested local pattern and challenge with nonlocal verifiers.
