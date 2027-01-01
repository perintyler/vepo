# How much can multiple proofs share?

The 106 ordered pair comparisons from the 469-commit Git panel need exactly **308 distinct parent rows** if persistence across queries is free. All 308 rows used by the independently minimum plans are each mandatory to some query. This is an exact statement in a readable immutable model, and a surprisingly favorable instance for independent optimization.

Use 32-hitting's unit ancestry DAG, two distinct tips per query, ranked IDs and unit multiplicities. Return maximal tips and the least-ID nearest common ancestor of those maxima and of both original tips (minimum total distance, absent on fewer than two sources or no common ancestor). Charge one for a trusted parent row's first acquisition. All finite acyclic completions of undisclosed rows, allowing fresh names in any tie position, must agree. Query outputs are independent. Cache membership, attempts, unknown corruption, timing and scores are unobserved.

A wrong combined answer differs on at least one query. Thus the minimal sets of changed rows able to alter the vector are the inclusion-minimal members of the pooled individual obstruction families. Equivalently the shared optimum is the minimum union of one sufficient proof per query. A sufficient joint set prunes separately to discoverable subsets by 32. Conversely execute those local proofs in query order with memoized acquisition. This transfers [implicit hitting sets](https://arxiv.org/abs/1102.1472) to shared evidence. It does not imply individually shortest proofs always minimize the union. Independent Sol overlap_review and study 35 address that failure.

For each row used, selected one incident singleton obstruction and tested withholding it even while disclosing *every other row in the whole Git graph*. All 308 left an unresolved answer by the exact completion test. The same 308 suffice with the 106 saved frames of 32. Row frequencies ranged from one to twelve, including 28 used just once.

|Requested scope|Row visits|Visible vertex occurrences|Arcs|Distinct fetches|
|---|---:|---:|---:|---:|
|Separate minimal proofs|1144|1375|1544|308|
|All reachable among pooled rows|5781|5887|7253|308|
|Full reachable graph|31734|31734|37043|468|

Running each small proof with caching saved 836 provider fetches compared to no cache. Eagerly exposing the entire pooled view for each verification increased arc volume with no further fetch savings. Full persistent caching of uninformed traversal is a stronger baseline for external traffic, leaving just 160 additional distinct reads eliminated by advice. No measurement of native latency or sender cost.

Using per-query breadth-first access through selected rows, LRU capacities 8,32,128,256 gave 1027,636,445,308 misses in natural order and 1089,679,371,308 reversing query order. At 128, full traversal had no hits in either order. Next optimize retained proof sets and group queries into waves.

Python 3.13.12, clean Vepo 2bb27f6, unchanged 118671d3c3d9573e8e4b50c4c858b9649d3e8da6f63f0512aa17f8ec3456f538 on d6036f206787580a4b0f6d8548b43e1579589ecf. Assertions enabled, X denotes Algebra Experiments. From the Slot

    export PYTHONPATH="$PWD/research/delta-algebra:$X/32-hitting"
    python3.13 -B "$X/34-bundle/start.py" | diff - "$X/34-bundle/start.txt"
    python3.13 -B "$X/34-bundle/check.py" | diff - "$X/34-bundle/check.txt"

Unknown inference cost. No builds or timing.

Evidence manifest SHA-256 16fa8f064eb22ee0cb1e77d191ffefd93d140dd7f74b263c7262a0f12b2cead4.
