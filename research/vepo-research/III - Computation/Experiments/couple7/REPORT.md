# A sharp two-fifths guarantee for a two-entry witness budget

A plan checked only between revisions can overestimate achievable reward by a factor of **exactly 5/2** with two witness slots and a byte budget. This closes the two-entry case left open in cuts2. The rounding also applies whenever a given boundary plan happens to occupy at most two entries per boundary under a larger entry limit. It does not establish a ratio for larger boundary populations.

## Statement

Fix a cold request trace, grouped into revisions with each identity requested at most once per revision. Acquire every input independently. A reusable exact witness has a fixed nonnegative size. Retaining it from one request until the next earns a fixed nonnegative reward. Distinguish consecutive hits even on the same identity. Bypass and release are allowed, the current operand is separate, and no prefetch or free external copy exists.

Let B be the optimum integral reward when capacity is checked only at revision boundaries. Let O be the optimum over all event cuts. With byte capacity C and at most two resident entries,

    2B/5 ≤ O ≤ B.

The upper bound is relaxation. For the lower bound, we round even a nonoptimal boundary plan to five feasible subplans. Each selected interval belongs to exactly two of them. Return the best. Rounding takes linear time once the selected intervals and chronological boundaries are supplied.

## Proof

Label every retention interval with two of five colors. The plan of a color keeps exactly the intervals carrying it. When two intervals coexist on a boundary, require them to share exactly one color. The two boundary intervals thus occupy three colors. Equivalently the five subplans contain two empty sets, each singleton and the pair. A singleton appears twice and leaves three colors empty.

Every interior live set lies inside the union of its neighboring boundary sets. Indeed no interval starts and ends within a revision. Sweep left to right and retain the colors of intervals continuing through each revision. Make the entire union fit in each color, even if some members never actually coexist.

- With two continuing intervals the boundary is unchanged.
- With one continuing interval, each side can have one other interval. The old other uses one color of the continuing pair and one outside it. Give the new other the remaining color of the continuing pair and a different outside color. With no old other either choice suffices. Old and new alternatives have disjoint colors.
- With no continuing intervals and at most one on at least one side, the two palettes need at most five colors together. Choose disjoint palettes.
- For two disjoint pairs, take a smaller member from each. Each is at most C/2. Give the new smaller member the color unique to the old smaller member and one previously unused color. Give the new larger member both previously unused colors. Only the smaller members share a color across the transition. They fit together.

This exhausts the transitions and preserves the invariant. Each color therefore obeys both limits at every event. The sum of rewards is twice the input plan's reward even with zero weights, tied sizes and arbitrarily long gaps. No distributional assumptions are needed.

For sharpness take C=3 with unit rewards and sizes a,b,c,d,e equal to 3,2,2,3,1 respectively. Use the five revisions [a], [b,e,a], [c,b], [d,c,e], [d]. The four boundaries fit all five intervals. At internal cuts the incompatible pairs a-b, b-c, c-d, d-e, e-a form a five-cycle. At most two intervals can be retained. One sweep returns bd, ce, be, ad, ac. Each is feasible. The ratio therefore reaches 2/5.

## Why the same invariant fails at three entries

Take capacity three in both resources. Use rows [x,h], [y,z,h], [u,x], [H,y,z], [u,H]. Sizes of h,H are two, all others one. Boundary pairs xh and uH and triples xyz and yzu all fit. Pairwise single-color intersection forces each triple to be a star or triangle of two-element sets. The triple xyz must be a star. Otherwise both colors of x also occur on y or z. The color x shares with h would then carry four bytes inside row two. Symmetrically yzu must be a star. Both stars use the common color of y and z. It therefore carries x,y,z,u inside row three, impossible. Dropping the extra invariant allows x,h,u,H to use colors 1,2 and y,z to use 3,4. This refutes the template only.

## Evidence, related work and scope

The residence-interval formulation is standard in [Berger, Beckmann and Harchol-Balter, section 3](https://www.cs.cmu.edu/~harchol/Papers/Sigmetrics18c.pdf). [Grandoni, Mömke and Wiese](https://people.idsia.ch/~grandoni/Pubblicazioni/GMW22stoc.pdf) study unsplittable flow with path capacities. Here we bound the cost of restoring omitted interior constraints, with both a cardinality and a byte limit. The earlier quarter guarantee used a [directed cut](https://people.maths.ox.ac.uk/scott/Papers/acyclic.pdf). The improvement here exploits a compatible pair across a revision that source-or-destination rounding can miss. No absolute novelty claim.

A fresh Sol challenger independently obtained the coloring and checked an example. The lead implementation checks 9,306 feasible local transitions at integer capacities zero through eight and 1,024 reward vectors on the five-cycle. A second checker rejects all 324 normalized pair-intersection assignments surviving the boundary conditions for the three-entry example, and finds an unrestricted assignment.

This mathematical study changes no Vepo code. Reference observer 9e5f871e9080bbb3145180dc1c81edb4c12f07603eefab921f212293927e6c5d on d6036f206787580a4b0f6d8548b43e1579589ecf. The theorem is for a separate bounded witness model. It predicts neither behavior of the non-evicting Git pool nor speed of the live text index. Manifest evidence.sha SHA-256 is 1589bb1605f47ca15de627d9fc30488cffe14cda4251ddb9e9bdeb6d5d0ac004. Replay from this directory with Python 3.13.12.

    shasum -a 256 -c evidence.sha
    python3.13 -B couple.py | diff - result.txt
    python3.13 -B three.py | diff - three.txt

The next question is whether a set of reachable label patterns can replace a single fixed invariant for larger boundary populations.
