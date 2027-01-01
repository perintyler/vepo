# How little can one author disclose?

After a sender commits to a path of touch counts x, a receiver chooses a path of counts y to minimize c(path) + x·y. Only the receiver knows its private cost c, which can include other fixed contributions. A deterministic single message must enable **any** exact minimizer for every private input. The objective value need not be reported. This is a best response to a fixed choice, with no privacy claim beyond the size of the signal.

## Threshold theorem

For sender inputs x and x' give each receiver edge e toll equal to the sum of x_f−x'_f over its mask. Define the spread as the largest absolute difference of total toll between two allowed receiver paths. For additive private costs it suffices to use **elementary exchanges** instead of all pairs. These paths agree except between a split and a rejoin where their subpaths have disjoint interiors. This is the [path-polytope adjacency condition](https://link.springer.com/content/pdf/10.1007/s10107-015-0885-2.pdf#page=16).

With rational private prices, join sender inputs by a conflict edge for positive spread. With integer prices, require spread at least two. In both cases the least number of messages is the chromatic number of this graph.

For necessity isolate the relevant pair with high penalties elsewhere. For additive prices penalize edges outside its union, which allows exactly the two choices for an elementary exchange. Use an edge present on one arm only to make the private cost difference lie strictly between the two opposing thresholds. Integer shifts are possible exactly for a gap of at least two. This forces opposite unique optima.

For sufficiency, in an independent class minimize the **average** of the candidate objectives. A move from the resulting path has nonnegative average change. In the integer case changes over the class are integers differing by at most one. A negative change for one member would force all changes nonpositive and the average negative. In the rational case all changes agree. For arbitrary route prices test all moves. For additive tolls split any competitor at common vertices. Its difference is the sum of elementary deviations, each nonnegative. This proves an exact common optimum. Sol message267_review independently established this threshold argument.

Rational compatibility is equality of the sender's dot products against the receiver path-difference generators of CROSSCOST. It is an equivalence, since any path difference is a sum of elementary ones. Integer compatibility need not be transitive. The two integer cost models also differ. On two successive diamonds each with one zero option and one touching the same file, sender counts zero and one give total spread two but elementary spread one.

## Polynomial spread, hard coding

All-pairs spread is longest minus shortest path. For elementary spread start with two distinct outgoing edges at each split and their signed difference. Advance the lower-numbered current vertex of the pair, adding its toll on the first side or subtracting on the second. Stop with zero additional difference on equality. All consumed interior vertices are strictly below both current vertices, so equality detects exactly the first rejoin. Maximize over moves and both orientations. Cache by the two current vertices. This costs polynomial work on a trimmed window without enumerating receiver routes.

Every simple graph occurs as an integer additive conflict graph. Make one receiver diamond per graph edge, with two fresh file symbols, one per arm. Its two endpoint senders have one extra touch on their corresponding symbols. Other senders touch neither. The elementary spread on this diamond is two for that pair and at most one for all others. A sender branch can supply its specified vector in a single job. If common snapshots are desired, append an edge on each branch updating every symbol to a new common value, giving an irrelevant constant vector. Use the same device at receiver joins. Thus minimizing messages is NP-hard even for explicitly supplied sender choices. The code reports a greedy coloring and a clique certificate. Only matching bounds imply exactness.

## Evidence

Run python3.13 -B -m unittest test_tolls. The spread algorithm agreed with path pairs on 200 seeded small DAGs. All 1,099 simple labeled graphs through five vertices were realized. On a two-diamond receiver and 511 nonempty classes of nine inputs the predicted compatibility agreed with testing 25 integer price vectors, and the common responder succeeded on every compatible class.

For the two active windows from mode zero of the frozen 264 Git input, the results below have matching cliques and colorings. Checked common answers for 32 integer toll assignments in each direction against every receiver alternative and every sender.

| Sender interval | Sender choices | Receiver choices | Rational messages | Integer route | Integer additive |
| --- | ---: | ---: | ---: | ---: | ---: |
| 158–173 | 25 | 6 | 2 | 2 | 2 |
| 239–281 | 6 | 25 | 4 | 3 | 3 |

In the first direction a single bit distinguishes the last enumerated path from the other 24, versus five bits for a raw path index. In reverse both three and four messages use two fixed-width bits. The cost model matters even when the encoded bit count happens to agree. A local repeated-pair price can be a nonadditive function of an entire path and requires the corresponding route column.

Next replace the committed sender by two authors who each know a private objective, and ask for a globally minimizing pair.

Sun Dec 20 03:19:54 UTC 2026 parent ec4f1e80e7d29ca1ababdf9ebdf77c99cd8acf7d630ed9b6b813bcd0025c9195 new 54b1154587c3cd82ae0cb9dd6d8dcb16f92782c9f0276d43269f859edd3241ab op 3557. Clean CLI MCP 2bb27f6. Verified 724 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 750 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol message267_review checked both private price models and the threshold proof. panel.py reads the 264 workflow and certificate. Next two private authors optimizing jointly.

Evidence manifest SHA-256 be00917a1b3225c9695d6451a28e4735aadc7a0cd81008598e12f107460db353.
