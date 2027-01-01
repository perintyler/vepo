# Sparse suffix costs and mandatory decision charges

For a linked program, fix any assignment and its bitwise complement. They use every stored token in every named pair exactly once across the two outputs. Fixed words are emitted twice. Relax all switches to a single switch by reversing arms as needed, retaining the two strings. This gives an exact two-row subproblem and a lower bound for arbitrary linked optimization.

**Pricing lemma.** If at least e names affect the output and each decision has charge T, then for any 0≤λ≤T, a valid lower bound is eλ plus the two-row optimum with test header T−λ. Every equivalent plan must use a test for each essential name. Reserve λ for every test before merging modes in the projection. This proves the bound even if several names overlap and need repeated reads. It certifies global optimality when a verified candidate meets it. Essential names can be proved by one single-flip difference each, or directly by cancellation for a name used in just one differing pair. The linked_bound implementation tests only a sufficient subset, making missing dependencies harmless. One may take the maximum over all assignment and price choices tried.

## Index

Let N count both target lengths and r count pairs of equally labeled positions. A sparse persistent index takes O(N + r log(N+2)) expected operations and space, querying any pair of suffixes under any of the three preceding modes in O(log(N+2)). Use doubled units, and subtract savings from the cost of storing both suffixes as test arms, without headers. A shared token saves twice its weight. The same recurrence for 75's single-bit premium uses half-priced arm tokens and free fixed text including its header, so sharing still saves twice the token weight in doubled units.

At each matching position (i,j) store the saving from sharing that token and continuing on (i+1,j+1) in fixed mode, excluding the cost of starting that fixed block. For any suffix the possibilities are

- Both empty, zero cost.
- No shared token. Pay the named header unless already testing.
- Share here. Use the stored saving minus the fixed header unless already fixed.
- Pay the named header unless already testing, then the fixed header, then take the largest stored saving among matches at or after both coordinates. The case with an empty initial gap is dominated by sharing here.

These are complete by merging adjacent same-mode blocks. Sweep the first index downward, maintaining a version of a segment tree keyed by the second coordinate for each row. Insert the best entry per column by copying the update path. Query the suffix maximum from the version for the requested row. Keep exact-position scores separately because a later row can dominate them in that column. Maintain pointers for linear output reconstruction. Grouping matches by token uses hashing. This synthesizes [sparse sequence alignment techniques](https://www.ics.uci.edu/~eppstein/pubs/EppGalGia-IAWS-91.pdf) with linked lower bounds and explicit continuation modes. Independent Sol sparse_view derived the prefix-potential equivalent and identified exact-cell retention and the empty gap caveat.

## Evidence

Git d6036f206787580a4b0f6d8548b43e1579589ecf clean Vepo 2bb27f6. Op 3214 from 0bb7ea63ee761141f9c612cab2301ecdb37a7fc92c102ef35b1fb8796adc3d73 to 214eafcaa29eb6362142212e8fd46513502ca4bb7ca0cff5c4d837730c9b1582. Sync and MCP digest checks, CLI audit of 149 retained plus 3 new paths and modes. Initial external audit mistakenly replaced Python string methods while adapting file names. Preserved failed_verify.py, rechecked ref and limited replacement to the path assertion. Configured vepo check scoped by CHECK_CHANGED_FILES ran formatting only with lockfile advisory. PYTHONPATH in order Slot research/delta-algebra and experiments 62-series, 50-anchors and 66-discover. Run python3.13 -B -P -m unittest -v test_sparse test_split test_once test_linked test_branch_map test_frame test_factor_graph test_binary_normal test_discover test_trace_verify test_trace_product test_trace_triple test_trace_pair test_trace_plan (74 pass), then python3.13 -B -P on oracle.py, no_header.py, bound.py, panel.py and price.py. Compare corresponding .saved outputs.

All binary words through length five, two header regimes plus zero test charge, token weights 1,3, both normal and premium. Across 31,752 trials compared 824,328 suffix cells in all three modes with dense 75 and verified full reconstruction. At 2,048 unique identical tokens the tree allocates 24,576 nodes. With 128 copies of one token it allocates 131,072, much worse than dense. Against 2,000 random exact 75 optima (seed 761), undiscounted proved 152, full discount 1,076, best of three 1,083, no bound exceeded the optimum.

Same 71 Git proposals as 74–75 (1,999,775 candidate bytes, 399,992 cells, 1,591 blobs and 48,886,358 provider bytes), 41 per menu, four plus bytes per line. Across complement pairs in the cyclic policy the index stores 544,817 tree nodes for 70,017 matches versus 944,604 dense cells, with 610,257 query visits. No wall-time inference or claim of avoiding overhead.

For the **independent named** policy, all old/new rows at λ=0 prove just 52 global optima, covering only 144 of 4,588,932 assignments. The total lower bound is 296,937 versus a verified read-once upper of 299,476. At λ=20 the total rises to 298,230. At λ=41, all 71 upper bounds are attained exactly. Hence every candidate here is globally optimal among all linked programs, even with repeated decision names allowed. No enumeration of the independent assignments. This concerns constructed programs from real histories, not original historical intent. Next ask whether disjoint edit arms suffice for global optimality of framed read-once programs, and separate the empirical success from a structural guarantee.

Evidence manifest SHA-256 66714dc43ccaaee4fb68e67d9fa9f57c0c9862daa7d6aa3341ea1005ea95bcf8.
