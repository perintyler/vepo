# Small lower certificates for the handoff budget

OBSTRUCT says that every triangular list of original foreign covers surviving in a local refinement forces its length in messages. Instead of searching for an optimal refinement, ask for a single list that works **simultaneously** against all refinements within height H. H must be at least the original critical path.

## A complete test for this certificate class

For each producer port x and consumer port y test whether some refinement of height at most H makes x precede y. Any path crosses an original foreign cover a→b. It suffices to try x ≤ a and b ≤ y. Both relations would be implied by that refinement, so imposing only those cannot violate its height. MAXPORT supplies a constant number of projected distance tests per possible bridge.

A list of covers certifies its length if and only if every later source is unable to reach every earlier target under this test. The quantifier is per pair. A single possible inversion breaks the proposed universal witness. To find the longest one, store the union of sources forbidden by all previously selected targets. For any original pair whose source is outside that union, append it and add the sources forbidden by its target. Each step strictly increases the union, so memoized longest-path search terminates. It can take exponentially many states. This is a constrained version of the triangular matching argument in TRIANGULAR, with diagonal choices restricted to original covers. The uniqueness criterion comes from [Golumbic, Hirst and Lewenstein](https://cris.haifa.ac.il/en/publications/uniquely-restricted-matchings/).

Verification uses no projected distances. Check that all pairs are original covers. For every required zero try every bridge in the full graph and peel ready jobs in parallel for H rounds after adding both comparisons. Reject if any trial finishes. For a witness of length w, m bridges, n jobs and e total covers this takes O(w²m(n+e)) list operations after cover extraction. The verifier assumes valid inputs with a feasible original height.

## Unbounded gap

Start with n independent requirements A_i→B_i and height cap three. Every individual inversion is possible by ordering its two producer jobs. The longest universal witness therefore has length one. Yet **every** refinement under the cap still costs n in the worst case.

To see this, a new cross incidence A_i before B_j must arise from A_i before A_j or B_i before B_j. A path using both local sides would have at least four jobs. Any index with an incoming producer comparison cannot have an outgoing comparison on either side, since either creates a four-job path through a matched edge. Dually an index with an outgoing consumer comparison cannot have an incoming comparison on either side. Thus in the directed graph on pairs every arc ends at a sink or begins at a source. There can be no directed cycle. Topologically ordering the entire graph gives a triangular witness of length n, dependent on the refinement. This separates one fixed certificate from certificates allowed to depend on the chosen ordering. At height four even a single notice suffices by placing one designated producer last and its consumer first, leaving the other producers and consumers unordered within their respective layers.

## Evidence

Run python3.13 -B -m unittest test_inevitable. On all natural posets through five jobs, nontrivial ideal cuts and feasible height caps through job count, 15,276 cases and 39,558 ordered candidate lists. The projected optimum agreed with exhaustive enumeration. The full-graph verifier agreed with an independently authored checker using all original foreign comparisons and literal round peeling. Also checked the length-one bound at matching sizes through 32.

Every one of MAXPORT's 248 chronological cuts at d6036f206787580a4b0f6d8548b43e1579589ecf and H=164 admits an exact lower bound this way. Used 6,696 bridge tests and 4,239 union transitions for discovery. All 247 nonempty witnesses passed full-graph verification. One cut has no foreign requirements. Counts for lengths one through four were 150, 76, 19 and 2. The four-step witnesses, in zero-based chronological coordinates, are

* cut 206 — (198,207), (201,206), (204,210), (205,215)
* cut 207 — (198,207), (206,208), (204,210), (205,215)

This verifies the lower half independently of the optimizing search on this panel. It does not prove that such a short lower certificate always exists. The complementary task is to package and validate the attaining schedules.

Sun Dec 20 01:54:02 UTC 2026 parent d4020a7eb44a59c1188da67a759112da4a39faf9b2e3e1c416f716f0b6611395 new 695e37941e70fb35e4efc2f2af577a045de52f6f1fa8e8ba931ab5440228447e op 3517. Clean CLI MCP 2bb27f6. Verified 649 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 671 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol lower_author independently provided the full-graph checker, used directly on small inputs. Git uses its cover-only adjacency-list adaptation. Module renamed to avoid 187 collision. Next executable plan bundle.

Evidence manifest SHA-256 95c6422efdf9a723f435e214d3f89a66ade8167abaff9617b60a61144b0834a6.
