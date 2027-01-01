# A deployment deadline priced before the target is known

Saved 72cf89dba1407f6d23dc1d395ffc4f569c39dbc54b7a6fb51792410085908543, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 1479d8a3b0af25ceadb8ba551edde128ec98db34f4207c56b5694293247f7804. Keep F362's robust model with unlimited workers. Fix the old delegation tree. Every module switches versions, even where targets agree. Buy eligibility for a temporary terminal version on any subset at nonnegative integer costs. The deadline D≥2 is in rounds, all destinations terminating at the sink are possible.

**Theorem.** One preparation set guarantees D rounds exactly when it hits the interiors of all descending paths of D+1 modules in the old tree. One timetable works against all destinations. Minimum preparation cost equals the largest multiset of those paths using each vertex internally at most its cost times.

## From scheduling to hitting

For necessity choose a new tree reversing one missed path and sending other modules to the sink. On every edge of that path the old child must leave old strictly before its parent enters new. Otherwise a partial round creates a two-cycle. Interior vertices have no fallback. Chaining D strict inequalities from the bottom departure to top final entry exceeds D rounds, even if both endpoints have fallback options.

Conversely give each prepared vertex departure round one and final entry D. A direct vertex changes one round after the latest old child departure, taking round one for a leaf. The first violation, whether a direct time above D or a prepared vertex with child departure ≥D, traces down D edges with direct internal vertices. This is excluded. Thus each old child leaves strictly before its parent enters new. At every partial publication an old edge can never point to a new vertex. Fallbacks terminate and each single version forest is acyclic, proving the guarantee. Sol price363 independently supplied the strict timing condition and path-incidence argument.

## Pricing and certificate

These interiors are directed subpaths, a special case of the network matrices used in [tree multicut](https://www.cs.mcgill.ca/~mohit/publications/k-multicut.pdf). Splitting each vertex into a directed arc identifies the interior incidence with path incidence on those arcs. Total unimodularity gives the duality. Here is a direct algorithm.

Process interior paths with deepest top vertex first. Add copies of each path up to its minimum remaining vertex capacity and charge the corresponding amount to its interior vertices. List each newly encountered saturated vertex, including zero costs, once. The list hits every processed interior. In reverse insertion order delete any vertex unnecessary for coverage.

Every retained vertex is saturated. A path receiving positive multiplicity cannot contain two retained vertices u above v. At v's deletion test failure some witness path contains v but avoids u and every other then-listed vertex. Its top lies below u, so it was processed strictly earlier than the positive path. It already had a listed saturated vertex then. Since v still had positive capacity just before the positive path, this earlier vertex precedes v and was still present during its deletion test. Contradiction. Thus each priced copy pays exactly one retained vertex. Total price equals total cost, and every feasible cover costs at least that by capacity counting.

## Checks

Python3.13.12 -B offline.py reproduces first.txt. 12498 weighted certificates through six modules with parents of smaller index, across deadlines and three cost patterns. For 104 preparation/deadline cases on two and three modules, explicit search over every acyclic destination, monotone transition pair and intermediate subset agreed on feasibility. 168324 units including replay. Inference unknown. This translates directed path covering into a precise ex ante deployment guarantee. Next reverse the order of quantifiers and let preparation depend on the destination.
