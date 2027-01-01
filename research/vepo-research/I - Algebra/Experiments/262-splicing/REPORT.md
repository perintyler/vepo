# When can teams choose optimal history segments independently?

Take a nonempty family of viable complete paths with common source and sink. Use original edge identities as symbols. A cut at a visited vertex v is free if any viable prefix to v can be combined with any viable suffix from v. This is a statement about the chosen objective and observer. It does not allow mixing mutually exclusive branches without a shared vertex.

## Exact signals

Read a suffix backward. Its residual is the set of prefixes still accepted. Determinize the union of DEADLINES automata by taking subsets of states on each input edge. Merge equivalent states bottom-up using the sorted map from edge to minimized child, with a common terminal for the empty prefix. This applies [acyclic automaton minimization as in Daciuk et al.](https://aclanthology.org/J00-1002/) to recognition of feasible reverse histories. Identical maps give identical continuation languages by induction, and a difference supplies a distinguishing continuation. Determinization can be exponential and the implementation caps explored subsets.

At a visited vertex the number of remaining states is the minimum number of deterministic one-way signals for a suffix holder to let a prefix holder test membership exactly. Equal signals for unequal residuals would fail on their symmetric difference. Sending the class suffices. This counts viable suffixes. Include an empty class if nonviable suffixes must also be reported. One state means free splicing. Unvisited vertices are excluded. If every visited vertex is free, the union of observed edges generates exactly the accepted paths. To realize any path in that union, inductively extend its realized prefix by splicing with a witness using the next edge. The converse is immediate by closure inside the union.

## Independent intervals

Count prefix and suffix multiplicities. A vertex is mandatory iff the sum of their products over its states equals the total path count. Cut at **all mandatory free vertices**. The intervals are simultaneously independent by splicing from left to right. This is the finest factorization by consecutive mandatory vertex cuts, since any such additional boundary would itself have to be mandatory and free. Other, nonconsecutive factorizations may exist.

For a free mandatory boundary use the prefix count of its unique state. Ratios of successive counts give the number of interval choices. To decode a local choice multiply its zero-based rank by the earlier boundary count and descend in edge order, skipping branches by prefix counts until reaching that earlier state. Concatenating the selected segments gives a complete accepted route, with each choice vector used exactly once. No enumeration of other intervals is needed.

Sol splice262_review checked these claims and suggested the diagonal and off-diagonal pair families on two successive diamonds. They have the same edge counts but disjoint sets of routes. Frequencies do not recover the compatibility relation.

## Evidence

Run python3.13 -B -m unittest test_splicing. The oracle enumerated all 274 nonempty subfamilies of complete DAG paths for sizes one through four and additional OPSPAN deadline families. On 24,125 families and 123,385 route occurrences, literal residuals, cut membership, edge closure and every decoded choice agreed. In 826 cases the edge union admitted unwanted paths.

At d6036f206787580a4b0f6d8548b43e1579589ecf **each of the eleven optimal work-span pairs separately** is closed under splicing at every visited vertex. Each family is exactly its union of edges. Five to nine independent intervals have more than one choice per family. The lowest-work family has factors 2, 3, 2, 2, 2, 3 giving 144 routes.

For the union of all optimal pairs the same construction finds 241 visited vertices, 296 states including acceptance, 178 mandatory vertices and 163 mandatory free cuts. At most three signals suffice at any one shared vertex, with three necessary somewhere. The three nontrivial intervals have endpoint indices (151,281), (281,286) and (294,298) with 3,564, 2 and 3 choices respectively. All 21,384 combined choices decoded to distinct valid routes with optimal original weighted costs. The unrestricted edge union admits 72,000 routes, including 50,616 unwanted ones. These are counts of combinatorial choices, not measured human coordination savings.

Next seek a single shared decision permitting teams to use local edge sets freely without fixing a precise tradeoff in advance.

Sun Dec 20 03:03:08 UTC 2026 parent 541958bc29bc902a96b7bb0f6ee329a40d6195147e79ace4aefdd943bc73a4bb new 6b23c93905aa283340d3e75b5b15d43bd176cdb767b70ee21e55d632cfbeaf90 op 3549. Clean CLI MCP 2bb27f6. Verified 709 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 734 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol splice262_review verified the splice and signaling results. panel.py reads caps from 248-conditional/panel.txt. Next shared signal covers.

Evidence manifest SHA-256 db1e204acaf7f1b85e3b3a2a50f5c762dbde166a2ee4e3afa984e971b75dac3f.
