# A single level of tree shape makes shortest compilation hard

SHORTEST.md solves flat exact plans. Now require exact input leaves
strictly below top-level roots and fixed output leaves strictly below
the same roots. No other comparable leaves are permitted. A primitive
script preserving this partial function must touch every root itself.
Otherwise an extra leaf under a fresh child could pass undetected.
Since a root is initially unoccupied, touching it successfully requires
making it a leaf at some time. This creates an ordering constraint
even when all original and final file paths are mutually incomparable.

## Exact reduction

For a directed loopless graph make one root per vertex. Give every
arc u→v a token with its own typed value, initially at a child of u,
finally at a child of v. Give each vertex one more local token moving
between two of its children. All endpoint names are distinct. Use
the same unit put, delete and move language as SHORTEST.md. Write
N for the number of tokens including local ones. The exact minimum
number of primitives is

    2N − maximum number of arcs directed to earlier vertices
         in a total vertex order.

**Lower bound.** Execute on the precise required input. Charge each
old path's first removal or overwrite, and each final path's last
creation or overwrite. Only a move directly from an old to a final
path can receive two charges. Its source still contains the original
value and its target retains that value to the end, so uniqueness
forces the specified pairing. Order vertices by the first time each
root becomes a leaf. Such a move must occur before that first time
at the source and after it at the target. A local token can never
provide a double charge. Thus every discount is a backward arc.
The proof allows arbitrary auxiliary paths, extra writes and reuse
of constants.

**Construction.** Process vertices in order. Move backward outgoing
tokens directly to already processed destinations. Delete other
outgoing tokens. Move the local token to the root and then to its
final child. The first move requires the entire region to be vacant
after removing its source, thereby testing all extra children.
Recreate forward arrivals from the known constants. Backward arrivals
will be installed later. Guard every original leaf exactly. Each
backward arc saves one and the local tokens pay for all root checks.
Recompilation verifies the whole canonical plan.

The largest backward subset is a maximum acyclic subgraph, since
any acyclic subset has a reverse topological order. Thus the optimum
equals twice the vertex count plus arc count plus minimum feedback
arc set size. This proves NP-hardness even for depth-two plans.
[Feedback arc set is already NP-complete on bipartite tournaments](https://www.sciencedirect.com/science/article/pii/S0020019006003474).
For this encoded family an order is a polynomial witness, so the
budget decision is NP-complete. The number of leaves and path records
is linear in graph size. No assumption about geometric locality of
software dependencies is needed.

## Solver and evidence

barriers.optimize enumerates vertex subsets and tries each possible
last vertex. Its added savings are the arcs from that vertex to the
rest of the subset. Time O(n² 2^n) plus reading the graph and space
O(n² + 2^n) for n vertices. barriers.synthesize builds and verifies
the actual script. Run python3.13 -B -m unittest test_barriers here.

On all 4,165 nonempty-vertex directed simple loopless graphs up to
four vertices, 98,697 total orders confirmed the optimum. Another
180 script checks reached the required output and rejected all 645
extra-child tests. Three bounded primitive breadth-first searches
through 241,541 transitions matched lengths 2, 4 and 5. This finite
oracle uses only the offered endpoint and root paths. The proof is
what excludes improvements by unnamed scratch paths.

For a synthetic migration sourced from the real Git tree
d6036f206787580a4b0f6d8548b43e1579589ecf, take one file per distinct
typed value in crates/<module>/, ordered by path. Assign its new
module by sum of extension bytes modulo the number of sorted modules.
Exclude same-module transfers and add a synthetic carrier per module.
The test yielded seven modules, 202 distinct values and 193 crossing
transfers. The verified script used 208 primitives for 200 tokens.
Alphabetical order used 338 by the same construction and reverse
alphabetical 269. Delete and recreate with local root visits costs
400. Only one arc had to forgo its direct transfer at optimum.
This intentionally skewed extension rule can favor one ordering.
It is a generated reorganization, with no claim that these moves
occurred in Git or that a repository was physically rewritten.

Local carriers make the lower bound attainable in every order.
Without them the cost of checking an empty directory may interact
with the very transfers being optimized.

Sat Dec 19 20:32:30 UTC 2026 parent f4151b263986b27aeac6c7cf7c95520340380d983dbea3d399b531fa36ab9a4b new 7abc13db303bcaa4b64c81dfcef15a8d741a62c6a5239a9b0edc54ec837bca7a op 3367. Clean CLI MCP 2bb27f6. Verified 385 retained 3 added bytes modes. Sync lifted 0. Scoped vepo check passed fmt only host lockfile advisory. 404 direct tests passed. From Slot export PYTHONPATH="$PWD/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here, both saved replays matched. Independent Sol barriers_review confirmed direct move argument. Costs unknown. Next complete finite event model for arbitrary exact roots.

Evidence manifest SHA-256 73dba0da60d91b31e7cd20b6e26a7655cba65f5246a86d8221dc930ae87e0b3e.
