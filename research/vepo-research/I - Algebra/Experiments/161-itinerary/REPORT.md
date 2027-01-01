# Two chains are easy, three are hard

Use GUARDS.md with R incomparable roots occupied at both ends. All unknowns are required, survive and move along disjoint nonempty open chains, with no closed survivor cycles. All other inputs and outputs are exact typed values. Each chain is a sequence of roots with the original unknown at each nonterminal root sent to its successor. Its head has a constant final value, its tail a constant initial value. Isolated roots have constants at both ends, which may agree.

Make a directed multigraph on values. Each chain gives a mandatory arc from its final head value to its initial tail value. Each isolated root gives a connector arc from final to initial value. Connectors may be omitted. Every used arc can be traversed only once.

**Theorem.** Minimum length equals R plus the minimum number of directed trails covering every mandatory arc exactly once and using any subset of the connectors at most once. Closed trails count as one and can be started at any arc. This extends the path construction in COVERS.md to repeated values, repeated transitions and long chains.

## Proof

Expand each trail into its sequence of file roots, in forward chain order. Delete the last exact leaf, move all predecessors forward starting at the vacant end, and put the first exact value. Across arc boundaries the matching values make the move correct. Test each original exactly or for presence as prescribed. Use one exact overwrite on each omitted connector. This works even if an exact value is unchanged since its guard still needs testing.

For the converse use independent unknowns fresh for the script. Mark first departures (removal or overwrite) of every initial root and last establishments of every output root. Even an unchanged root has both events, since otherwise presence or the exact value could not be checked. A pairing in one operation saves one from 2R. Same-root pairs are overwrites of isolated exact roots. Distinct-root pairs are moves along prescribed unknown links or transfers of equal constants. They form a directed path forest. A nontrivial cycle would force first departures to occur strictly earlier than themselves by following each edge to a destination that must already have been vacated. These constraints also hold with arbitrary temporary paths.

Restore every missing prescribed link in that forest. Its source has free outdegree and its target free indegree since only that move can pair these endpoints. If a cycle forms, remove a constant-transfer edge of that cycle. Such an edge exists because prescribed links form open chains. Pair count never decreases. Remove same-root pairs from consideration along with their roots. The remaining R' vertices with P' pairs form R'−P' paths, counting isolated vertices. Contract each chain along its restored links, obtaining trails as above. Ignore paths with no mandatory arc. Since R'−P' is at most original length minus R, this proves the lower bound.

## Threshold

One mandatory arc needs one trail. With two, a single trail exists precisely when either order can connect the first end to the second start through connector arcs. Breadth-first search suffices including zero distance. With **three** mandatory arcs even deciding length at most R+1 is NP-complete.

Use the two-pair directed vertex-disjoint paths problem with distinct terminals, from [Fortune, Hopcroft and Wyllie](https://doi.org/10.1016/0304-3975(80)90009-2), also stated in [The Directed Disjoint Paths Problem with Congestion](https://arxiv.org/abs/2507.12096). Split each vertex into in and out with one connector in→out. Make a connector out(u)→in(v) for each graph edge. Add mandatory arcs

    fresh source → in(s1)
    out(t1) → in(s2)
    out(t2) → fresh sink

The first and last are forced to the corresponding ends of a single trail. The middle separates the two connector walks. Capacity one on every split vertex enforces exactly the required disjointness, and disjoint paths yield a trail. Represent each mandatory arc by two roots and one unknown, each connector by one exact overwrite. This is polynomial and membership follows from REALIZE.md. The boundary is sharp in the number of open chains, even if each contains only one unknown. This pinpoints how consuming a shared intermediate value differs from independently checking pairwise reachability.

## Algorithm and checks

itinerary.minimum handles up to two chains by reachability and otherwise enumerates connector subsets unless one trail already suffices. For a fixed subset, a weak component with edges requires the larger of one and the sum of positive outdegree imbalances. For attainment connect deficits to a hub and the hub to surpluses, adding one round trip to each balanced component. An Euler tour split at the hub supplies that many trails. Omitting unnecessary connector-only components is allowed in subset enumeration. Parallel edges remain distinct via their file names. The general search is exponential in connectors.

Run python3.13 -B -m unittest test_itinerary. Matching against an independent first/last event bound gave equality on 4,250 small multigraphs with up to three arcs of each kind over two labels or two of each over three. Fifty seeded five-vertex split-terminal tests gave 17 yes and 33 no, matching direct terminal checks, including contention for the only internal vertex.

On the first-parent history at d6036f206787580a4b0f6d8548b43e1579589ecf, use all 1,317 exact old-to-new typed transitions at modified file paths as connectors. For each of four frequently edited files use two synthetic chains whose gap is the first old value to last new value. The 1,321-root words took 1,322 edits with 119, 97, 59 and 58 connectors respectively. Reversing the requested gap took 1,323 in all four cases. Recompilation checked all domains. The workload is synthetic. Saving one primitive via long transfers may harm parallel execution, a separate objective.

Sat Dec 19 21:01:46 UTC 2026 parent a2d56b5b12d8e2ec7140c42abe1c807bc87cecdc6578cac4f057d95cf956d431 new 6c008842749a91bc561cdaea8c7e3ab914a8f580835c9bcc93beb5edbadd02b9 op 3380. Clean CLI MCP 2bb27f6. Verified 406 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 425 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol itinerary_review confirms capacity reduction, corrected guard baseline in validator. Next exact work and depth.

Evidence manifest SHA-256 fbd15a080421f53678901556689cbb407f53d0c2e7b0ce7fc58aaafee6de5c17.
