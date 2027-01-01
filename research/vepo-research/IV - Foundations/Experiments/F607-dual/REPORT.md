# Cost of realizing a shared comparison state

Saved e75a4cc97bf289e8d9104cdfe6cc6953f8573699d267272d3e2b585f2bc55397, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence c7040756140fd6904d9d82744605804377122b675b7732d17e598f8e71aae00f.

Let P be any noncrossing partition of n transition positions. Seek a panel of interval comparisons inducing precisely these classes. Group the n circular gaps by joining two when the interval between them is a union of P blocks. Equivalently they lie in one complementary block F of the [Kreweras complement](https://users.math.msu.edu/users/earnshaw/research/kreweras.pdf). The exact cost is

    sum over |F|≥2 of ceil(|F|/2).

Indeed the gap relation is transitive by symmetric difference with complementation as needed. It is the coarsest compatible gap partition. Two gaps can join only if their chord crosses no P block. Conversely all equivalent gaps may join, since interleaving compatible chords would make all four endpoints equivalent by splitting the circle into sectors that are intersections of their two cuts. Thus the gap partition itself is noncrossing.

Every useful comparison uses two gaps of a single F. A singleton gap has equal neighboring P labels, and conversely. Equal neighbors plainly prevent an endpoint. For differing neighbors F606 supplies a separating panel so some legal comparison uses that gap. Therefore every nonsingleton F needs all its gaps covered. Pair opposite gaps within each F, duplicating one when odd as in F606. This preserves P and separates every sector between consecutive gaps of F. Any two distinct P classes can be distinguished by some legal comparison by F606, hence occupy different sectors of that comparison's F. Sol independently proved this via the bipartite incidence tree.

When every P block is occupied and has at least two positions, let K count singleton complement blocks and O count nonsingleton odd ones. F606's completion charge is ceil(K/2). The setup plus completion costs exactly (n+O+(K mod 2))/2 comparisons. In the paired examples 11 22 ... hh and 12...hh...21 the costs for setup and completion exchange almost completely. For the nested case the h−1 internal cuts separating successive classes each have exactly two compatible gap endpoints, so setup costs h−1 and completion one. For contiguous pairs both costs are ceil(h/2). The odd penalty means imposing an intermediate state can cost extra. For h odd the two totals differ by one.

Python3.13.12 -B offline.py reproduces raw minimum setup costs by breadth-first search and tests the complementary constructions and parity accounting for all 624 noncrossing partitions of two through seven positions. 312990 inclusive units. Inference unknown. Next determine the price of refining an arbitrary intermediate state to a specified finer one.
