# The first unsafe file recombination among all near-optimal sources

Let A(k) contain all legal hunk assignments at line insertion/deletion distance at most the minimum plus k. Project A(k) onto each file and take arbitrary independent combinations of those projections. When can a combination violate the lexical rules? The distance of the combination itself may increase. This study uses no offer lists, parser labels or compilation assumption.

|Triple|Minimum|First unsafe by hunk|First unsafe by file|Files|Safe blocks at +20|Largest block at +20|Largest block unbounded|
|---|---:|---:|---:|---:|---:|---:|---:|
|021|12243|0|14|151|146|6|143|
|604|9541|14|18|80|77|4|74|
|513|5862|11|29|56|56|1|51|
|615|7516|5|5|73|69|5|67|
|402|4792|2|2|46|42|4|44|

Thus all five optimal sets are closed under independent file recombination. Cost also remains optimal there by additivity and the global floor. The first violating pair in 021 combines lease_client.rs and store.rs projections witnessed at 12243 and 12257. Each of the five first failures was reconstructed from two legal maps, independently rescored and checked against a full lexical rescan. Each mixed map failed. At +20 the unrestricted 021 result differs from the smaller offer list in support63.

## Exact test

For each lexical clause and each subset of its at most three literals, compute the minimum legal cost simultaneously falsifying that subset, with impossible conditions priced at infinity. For a partition and a clause take the maximum of these minima across touched blocks, each constrained to falsify its own literals. A violating recombination supplies all the witnesses. Conversely such witnesses can be chosen independently to violate that clause. Take the minimum over clauses and subtract the floor to obtain the first unsafe radius.

Use shell48's exact alignment separators, equality substitution and scope reduction. Add original clause scopes after equality substitution to the elimination graph as queries. Assign each local factor to its earliest variable. Link each bag to the earliest subsequent separator variable or the empty root. Running intersection holds by fill. Compute messages in both directions, minimizing local cost plus all other incoming messages per separator assignment. Unavailable entries are impossible. Removing a neighbor contribution uses a count of impossible messages so no infinities are subtracted. A bag's local cost plus every incoming message gives the exact minimum conditioned on any assignment of its variables by tree separation. Thus all subqueries of an original clause share a single table. Recover witnesses by following incoming argmins in both directions. Compare [factor graph message passing](https://people.cs.pitt.edu/~milos/courses/cs3710/readings/Graphical_models/factor_graphs_inference_1998.pdf). The application is an exact recombination threshold over software edits.

If every current block can locally falsify its literals, some union must become unable to. Two blocks force a merge. With three blocks, exactly one helpful pair forces that pair, and no helpful pair forces all three. Iterate. Multiple helpful pairs may leave choices, in which case merging any such pair suffices for that clause and coarsening preserves safety. No such ambiguous cases remained at reported levels, so the reported partitions are finest. The large bound 10^8 exceeds every possible distance by the byte limits on the two endpoints and target. Sol radius67 showed nonuniqueness on three Boolean files with clause ¬a or ¬b or ¬c at Hamming radius one about 000. Any merged pair suffices but singles fail. No unconditional finest-partition theorem follows.

## Work and replay

Calibrated widths 4,6,6,5,8. Across these cases at most 8325 visited bag rows in both sweeps combined and 78948 factor and neighbor charges for one run. Discovery charged 1060244 to 1706644 alignment slope updates and 1200 to 3008 local mask evaluations per frame. Width can be exponential in effect, with no general bound on alignment scopes. Seed 6701, 145 tiny systems, 9956 masks, 3996 partial queries and 6671 recombinations, exact agreement. An initial import failed after sourcing the path environment from the wrong directory and was repeated from Slot.

Private c1dff2d2e8fff2906207ff5931267aff267d4ae758e6f51f4ef22c329e71f055 on d6036f206787580a4b0f6d8548b43e1579589ecf. CPython 3.13.12. trial.txt lists all five full Git triples in input records and failing masks. From Slot run bash "$E/replay.sh" with E naming radius67, optionally passing absolute obligations11 and search14 caches. Syntax and constituent commands verified. Evidence de3c8f745c72428fa4a804b59d90803868d773476613fd4dcc2e99223dbf2005.

Next use safe blocks to count and optimize independent source menus with implicit local domains ranging far beyond 16 options.
