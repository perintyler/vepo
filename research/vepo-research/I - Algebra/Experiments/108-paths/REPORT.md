# Hard inspection histories on four-slot paths

The lifetime-cover decision in LIFETIMES.md remains NP-complete for
the fixed verification contract of DIRECTED.md even when the test
incidence comes from SURGERY.md with disjoint paths of two or four
token slots. All starting outcomes are known. Each announced edit is
one physical overwrite. Overwriting the same value counts as a reset.
The policy must certify against independent test outcomes. This does
not prove hardness if one can infer additional token relationships,
skip no-op invalidations or change the comparison graph.

## Two runs per vertex

Reduce from [Vertex Cover on subcubic graphs](https://www.cs.yale.edu/homes/aspnes/pinewiki/attachments/MarkovChains/alimanti-mis-cubic.pdf)
with n nonisolated vertices and m≥1 edges. Join every odd-degree
vertex to a fresh dummy. Traverse the component of the dummy by an
Euler circuit starting there and erase the dummy edges. Append the
edges of the remaining even components in any order. At a cubic
vertex one pair of original edges is traversed consecutively because
only one transition involves the dummy edge. This pair cannot wrap
around the start. Other vertices have degree at most two. Thus the
positions incident to each vertex form at most two runs.

## Encode the gaps

Use one stage per edge t, with descending target rank p=m+1−t and
B=n+1 isolated failures at every rank 0 through m+1 as in LIFETIMES.
A variable test x of rank zero belongs to each vertex. Open its first
lifetime just before its first incident stage, close it after the last,
by resetting x at each boundary. With no gap, x is a single test on
two token slots. If the runs leave gap [a,b], use the path

    A --x-- B' --f-- C --z-- D

with f at rank zero and z at rank m+2−a. Start tokens at 0,0,1,0.
Writing A resets x. Writing C after stage b resets f and z together.
Before the gap the target prefix sees both neighbors of f, so f
points nowhere. Although z initially fails, its neighbor f has
strictly earlier rank, so z cannot point at f or supply isolation
credit. In the gap f points at x, exempting it. After the gap both
failures have been reset. Thus exactly two variable first lifetimes
are exposed at each target stage, those of the edge endpoints.

After opening variables at a stage, reset B(p+1)−1 private rank p
filler tests once each and then again to close. Close ending variables
and clear ending gaps after the fillers. Finally reset every isolated
failure. Use separate two-slot paths for each filler and isolated
failure, initially 0,0 and 1,0 respectively. Every write places zero
in the first slot of its pair or in A or C as above. Hence every
reset test really passes on this trace.

The final full prefix forces a payment per distinct reset test for
its last lifetime. Virtually pay those at birth. At the peak of each
stage the target prefix has capacity B(p+1), because the only arrows
are disjoint. Its two exposed variables and B(p+1)−1 fillers force
one additional payment. Replace any local filler payment by an edge
endpoint, obtaining a vertex cover. Conversely pay for the variable
first lifetimes of any cover. Every target constraint then holds,
including partial filler loads. Lower prefixes see at most n variables,
higher prefixes gain B extra credits and see at most n variables plus
the fillers. Outside filler stages only variables need consideration
and all have closed before removing isolated failures. Thus the
optimum is the forced baseline plus minimum vertex cover size.

## Compile as software alternatives

For each rank introduce one Boolean choice, with the feasible family
requiring exactly one enabled choice and cost its rank. In both
layouts the disabled word is empty. For the enabled word list the
left endpoints of all tests of that rank on one side, the right
endpoints on the other. Share the physical slots just specified.
Order x before f. The successful unions of SURGERY.md attach
exactly these directed edges since each extends a path at its tail.
All ranks are useful because each has a private isolated test.
Consequently the current cheapest disagreement is exactly the first
failed rank, with the empty answer on complete agreement. The
construction is polynomial and membership follows from LIFETIMES.md.
Sol pathhard independently checked the Euler ordering and gap
activation and flagged the need to account for z while visible.

## Evidence

Sat Dec 19 17:08:09 UTC 2026 Slot 19 op 3282 8d17b2447ea5f802d04b177bc0393874bdaf374f6e24fea9cc51c4ad15eec8fa parent 475682161cb018ea8650b6c7ab0d17a457f5cf8b98879d84d5665f36af492267. Synced 242 retained and three new paths. Scoped vepo check fmt only with host lock advisory and 229 direct tests passed. Usage at 55 guarded edits, one earlier missing read and no bypasses. Replay oracle.py from Slot with research/delta-algebra on PYTHONPATH and python3.13 -B -P. Saved replay matched byte for byte.

All nonempty labeled simple graphs on 2 through 4 vertices and 16 seeded larger subcubic cases through eight vertices matched exact cover by enumeration. Of 87 cases, 75 invoked 96 with the one-hot schema and checked the emitted path edges and each live answer. All 87 checked physical equality for every reset endpoint. Totals 21,055 writes but only 2,933 changed tokens, 21,152 test invalidations, 12,091 forced inspections plus 172 optimal residual. 86,855 multicover rows and 655 search states. The baseline dominates. Sol pathhard independently checked ordering and gap activation. This does not settle the smaller path boundary or genuine token-optimal verification. Experiment 109 focuses on the latter to test how much independence costs.

Evidence manifest SHA-256 a4130a10e8849e4a61b1d8c92da4b2302830cf7f2168d1e828d51c5808adff26.
