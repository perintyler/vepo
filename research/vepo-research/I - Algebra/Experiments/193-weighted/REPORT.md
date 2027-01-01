# Exact independent byte count for a software history

**Four registers are necessary and sufficient** for exact independent union of arbitrary completed down-sets of the 249 same-file-ordered jobs at d6036f206787580a4b0f6d8548b43e1579589ecf. Each register is a byte. Its next value may depend only on its own two input values. Local operations may be arbitrary functions. Encoding and decoding can use all registers. ISOLATES constructs four. Here is a computational proof excluding three.

## Price the capacity constraints

By LANES every feasible representation induces a vertex partition. For each part count the cliques in its induced incomparability graph including the empty clique. The four universal vertices multiply these counts by powers of two. Remove them as in ISOLATES. For residual count vector x and capacity vector C, any nonnegative price vector p gives a necessary condition

    min over colorings of p · x ≤ p · C.

We can use a different price for each C. Sort capacities decreasingly by renaming registers. Enumerating distributions of the four removed vertices gives the entire table.

| residual capacities | limit at (1,1,1) | limit at (1,1,5) |
| --- | ---: | ---: |
| 256,256,16 | 528 | 592 |
| 256,128,32 | 416 | 544 |
| 256,64,64 | 384 | 640 |
| 128,128,64 | 320 | 576 |
| **certified minimum at least** | **407** | **605** |

Every row violates at least one necessary condition. This rules out even a representation with redundant or overlapping information in the bytes. It leaves open how much sharing between registers can help.

## Scalar minimization permits exact compression

Group vertices having identical open neighborhoods. They are mutually nonadjacent. With outside colors fixed, each vertex of a group contributes the same function of its own color. No clique can contain two of them. Recolor the whole group to one minimizing color without increasing cost. Do this successively to an optimum. The result is optimal and constant within each group.

In the quotient, every pair of groups is completely joined or disconnected. Weight each clique by the product of its group sizes, counting all ways to lift it. This preserves the exact scalar minimum. It would be unsound for simultaneous capacities. Four vertices of an edgeless graph can fit two registers of three states each by splitting evenly, whereas a monochromatic assignment requires five states.

## Lower bound through a sparse graph

weighted.skeleton uses min-degree elimination with fill, then builds bags in reverse. Give each vertex at most w later neighbors from one existing bag, adding a new bag containing them and itself. Thus its later neighbors form a clique in the auxiliary filled graph. For the objective take only edges in both the original quotient and this auxiliary graph. Nonnegative prices make deletion a relaxation. Using fill edges in clique counts could invalidate the bound.

Charge each retained nonempty clique to its earliest eliminated vertex v. For a proposed color, the local charge equals its price times the multiplicity of v times the total multiplicity of cliques among its later retained neighbors of that color, including empty. Compute this last quantity by pivot recursion with the pivot multiplicity on inclusion.

Use [bucket elimination](https://ics.uci.edu/~dechter/publications/r48b.pdf). For each coloring of the later bag neighbors, add all child functions to the local charge and minimize over the color of v. Send the resulting function to its first remaining argument. All other arguments belong to that vertex's bag by the filled clique property. This sums and minimizes each eliminated contribution exactly once. Sum constant messages and add one empty clique per color. For k colors each vertex needs at most k^w separator rows. The implementation caps rows and memoization, with no claim of a polynomial bound for unrestricted width.

## Checks

Run python3.13 -B -m unittest test_weighted. Compared full-width optima and width-two lower bounds against direct ideal projections on 254,253 three-colorings across 1,099 forward-edge DAGs through five jobs, including zero and unequal prices.

On the pinned history the quotient reduces 245 vertices to 128. Width eight gave 407 in 152,920 rows. Width ten gave 605 in 781,306 rows. A separate implementation checked the bag property, recomputed the quotient from raw neighborhoods and matched both minima using subset sums over explicit cliques and base-three array indices. The graph construction and chosen bags were shared. Before compression, width eight with fill gave only 349 at equal prices. Three bounded relocation searches also failed to fit three registers. The proof uses only the certified inequalities.

Sat Dec 19 23:05:53 UTC 2026 parent 920ffa4deb457bfb8824c5c1342fe43a70bc53011413916b2d03220b900cb735 new 7021cbc931679052ec4e0cf5f46dd0be8ace46f0dd818522cf57bbb16fe4b2c1 op 3434. Clean CLI MCP 2bb27f6. Verified 502 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 520 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol weighted_review checked elimination and dual_author provided the second verifier. Next allow shared side information.

Evidence manifest SHA-256 5362f47ce1f66cccdf3fb3e0d69a11e6bd5a3205d0908fd2a4ab6232b133a242.
