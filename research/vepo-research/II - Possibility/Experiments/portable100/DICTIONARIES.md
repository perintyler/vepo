# Exact dictionaries for whole-file version mixtures

What is the minimum number of source maps that collectively exhibit **every possible lookup trace**? A lookup starts at a function spelling. For each query source and each starting spelling, some stored source must give the same trace. Different lookups may match different sources. A dictionary is a nonempty set of whole source maps.

The verifier proves the minimum for the five pairs in dictionaries.json. It checks supplied coefficients and structural conditions against saved bytes, without materializing any composite source. The scale is a property of this storage objective. These numbers do not measure time saved, buildable versions or necessary compiler evaluations.

|Pair|File choices in bits|All roots on one common anchor per query|Minimum with separate matches|
|---|---:|---:|---:|
|021|151|2^148|4981996002173290583241391958147465216|
|402|46|2^46|377957122048|
|513|56|2^56|318583494148096|
|604|80|2^80|78446527034305353351168|
|615|73|2^73|815715053746721390592|

Run in the repository root with assertions enabled and the dependencies listed in REUSE.md. The input is trusted and bounded. The command uses Vepo reads, Python 3.13 and a temporary C parser built from pinned cached dependencies. It never executes the Rust inputs.

    set -o pipefail
    python3.13 -B research/possibility/dictionaries.py | diff - research/possibility/dictionary_counts.json
    python3.13 -B -m unittest discover -s research/possibility

## From source to predicates

For each tracked Rust file under crates choose its old or new bytes independently. Missing and empty both mean the empty string. Varying paths are numbered from one in sorted order. Zero selects old. Parse each distinct nonempty variant per path as in REUSE.md. Follow calls transitively by terminal spelling. Each name reveals per-file bags of function bytes, retaining multiplicity and observed absence. This observer includes parser recovery and spelling collisions. It does not resolve Rust bindings. Pair histories overlap.

At a name, each changing bag reveals exactly its file bit. Check that equal bags determine the same outgoing names. Every edge is unconditional or guarded by the corresponding file literal, with parallel edges allowed. Propagate the enabling conditions of paths from main using a least fixed point of Boolean decision diagrams. Recorded reach includes cycles. A bit is read when any reached name reveals it. Seeing every root on one common anchor fixes the union of all such local supports, giving the third column.

A trace reading w distinct bits fixes exactly those bits. Replay from any matching assignment follows the same questions and recovers the same answers. Under uniform independent choices it therefore has probability 2^(-w). Its contribution to the mean of 2^w is one. Diagram.moment computes this mean by splitting the multiset of read predicates on the earliest variable and averaging the two branches. Repeated predicates must retain multiplicity. This gives the exact trace count of main, a lower bound for every dictionary.

## One representative per main trace

Write A for main, B for a secondary root, H for the bits always read by A. Keep each A trace's answers. Fill every unread digit using the parity of the H bits selected by its row mask in dictionaries.json. Missing rows select zero. Pair 021 adds two conditional offsets described below.

For digit j seed every name revealing j with the complement of the A-read predicate for j. Propagate backward with edge guards. The resulting predicate at B says exactly when B reads j but A does not. Skip names that A always reaches. A contributing path through one would also let A reach j, contradicting the seed. This relative computation avoids compiling a full decision diagram for each secondary trace count.

Fix a target input. Pair 021 holds eight control digits fixed. Other pairs need none. Relax all guards except controls to overestimate B's read set. Choose spare digits from H outside controls and that read set. For the current control assignment collect every possible exception j. Verify that the coefficient rows of these exceptions, restricted to spare digits, have full row rank over the binary field. Where 104 needs a conditional offset exclude its offset support from the spare digits first.

Full row rank allows the spare bits to set every required parity. Varying them preserves B's trace. Now take the completed A trace on this adjusted input. Every B-read bit either survived in that trace or was supplied by a solved parity. A may change the set it reads during adjustment. In some cases we first set 79 to one if invisible, then exclude 79 from the spare digits and recheck the exceptions under this restriction. The same argument applies. On four pairs this proves equality to the lower bound.

## Pair 021

When filling 104, XOR in digit 60 if A read it, and digit 84 when digit 15 is zero. A always reads 15 and reads 84 whenever 15 is zero. The verifier checks that the offset is constant while solving each relevant system.

Three secondary roots need one more argument. These are run_cached_build, run_sdk and run_sdk_configured. The only unresolved triple is M=(104,121,133), with spare digits F=(10,62). Each pair of the three rows is independent on F. The actual exception predicates are independent of F, which is stronger than checking rank separately at each input. With all three exceptions active, the four assignments of F produce all triples of one parity. Hence the only possible misses satisfy all three predicates and have the wrong triple parity. The verifier checks that these cases lie in a cube C with 133 set to one. C fixes the 26 digits of FIXED to the pattern ONES in dictionary_proof.py, leaving 133 free.

Clamp C in the graph and examine both values of 133, retaining the original read masks. Outside F and M, call the primary read set J and the secondary read set K. The verifier proves the following facts.

* A reads J and F. Each of the three B roots reads K, 104 and 133, plus 121 when 133 is one.
* K is contained in J. Both depend only on base coordinates outside F and M. J includes all the controls of C.
* Within C, A sees both offset digits. The sum of the three filling forms is a parity of always-present J digits. Its coefficients include every possible difference between J and K.

If K is strictly smaller, flip any bit in J outside K. The B trace is unchanged. The flipped input either exits C or toggles the parity, so the trace is covered.

Otherwise fix the values on J. This defines a cell lying entirely in C. Both read sets remain fixed by replay. Four A traces meet the cell and six B traces are confined to it. Pick one row per A trace from any cover. At most four of these rows can lie in the cell. At least two more are necessary. Adding the two missing parity patterns with 133 one suffices for all three secondary roots together.

These equality cells are disjoint. Count them by conditioning on C and averaging 2^(|J|−26) times the indicator of J=K. This is the same moment computation with an additional predicate. Exactly 28560872488395614252433408 cells require two rows each.

The result is a certificate for these data. The algorithm can reject other families, and intermediate decision diagrams and span checks can grow exponentially. No rank search or materialization of the final dictionary is required for verification.
