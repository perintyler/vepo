# Which disagreement deserves the next independent check?

A simple strategy achieved the fewest possible isolation checks on all four maintenance graphs under the study's stopping rule. Run the probe shared by the most pending incidents, update the graph, and repeat. Preserve exhausted incidents for review. More expensive planning did not save a further probe here.

## New observations on archived contributions

The predeclared protocol and transfer plan are in PLAN.md, SPEC and TRANSFER.md. Two fresh Sol authors supplied alternative schedulers. An independent Sol author supplied a held oracle. A Luna reviewer saw anonymized implementations. Both passed the independent and original tests, met both 300,000 raw and 24,000 uncached input plus output token ceilings, and stayed below 12,000 source bytes. The residual-family recurrence won by combined submission bytes, 6,882 against 7,465. Count one new accepted unit. Both alternatives were pinned independently and syntax checked against exact revisions. Additional wrapper, proofs, adjudication and maintenance repairs receive no authorship score.

We combined unique code and test bytes from the prior two maintenance waves by task, including unchanged base code left by failed submissions. Every vertex carries original Delta receipts. Repeated bytes on different revisions are pooled only for this isolated experiment with frozen dependencies. We executed 184 pairs plus four reference controls on CPython 3.13. All controls passed. The matrix is newly measured on known historical tasks. It includes no fresh independent sample of maintenance authors.

Each failing pair creates an edge between a code probe and a test probe. A code probe checks the implementation against a held suite. A test probe checks authored tests against the integrated maintenance reference. A hit shows a discrepancy in that isolated comparison. It can be a different discrepancy from the original one. It neither proves fault nor certifies compatibility. Stop probing an incident when it has an isolated witness or every endpoint was tried. The latter remains unresolved if there was no hit.

| Task | Pairs | Failures | All probes | Code first | Tests first | Degree | Adaptive | Minimum | Unresolved |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Process tracking | 56 | 19 | 15 | 9 | 9 | 3 | 3 | 3 | 0 |
| Queue ledger | 56 | 34 | 15 | 13 | 11 | 9 | 9 | 9 | 3 |
| Trace parser | 42 | 27 | 13 | 10 | 8 | 5 | 5 | 5 | 0 |
| Load guard | 30 | 14 | 11 | 8 | 9 | 6 | 6 | 6 | 2 |
| Total | 184 | 94 | 54 | 40 | 37 | 23 | 23 | 23 | 5 |

We ran the adaptive sequence before collecting the 31 remaining outcomes for counterfactuals. All 54 probes count as research cost. The 23 selected probes contained all 16 isolated hits. For every one of those hits an edge had no alternative positive endpoint. The seven other selected probes exhaust the five unwitnessed edges. All 23 were therefore mandatory in hindsight under these semantics. See bounds.py. This is a 57.4% reduction in optional follow-up checks relative to trying every endpoint. Including pair construction and controls, 211 versus 242 checks would be required. An existing failure feed could remove that construction cost. These observations establish no reduction in total inference cost.

Every initial component exceeded ten vertices. The original policy fell back to degree on five decisions, then used exact planning on the smaller components. The expanded exact implementation later matched the count with no fallback. An assumed three-quarter code hit chance and one-quarter test chance used 24 probes. Reversing those priors used 23. Real outcomes can be correlated. These are scheduling assumptions only.

## Structure of the search

A singleton is mandatory. Move it forward for internal value calculations while preserving all first actions that could tie lexicographically. Two vertices with identical incident edges after removing their own names, costs and probabilities can be exchanged. Evaluate one representative. See final/README.md for the proof and trusted round protocol. Wave 6's guarded editor applied these changes to the selected implementation at ae04d7d66009. The independent reviewer checked 32,512 three-vertex families, parameters and partial findings against an unreduced oracle. The original authors' two solvers and the optimized one agreed exactly on first action and expected cost at all four full graph roots, beyond the original ten-vertex contract.

| Algorithm | Memoized state evaluations | Action evaluations |
|---|---:|---:|
| Alternate availability and incidence masks | 41,060,629 | 48,551,088 |
| Selected residual families | 334,356 | 2,191,458 |
| Mandatory checks only | 258,212 | 472,694 |
| Equal links only | 11,582 | 37,695 |
| Both reductions | 8,629 | 11,135 |

These counters measure recursion bodies and evaluated candidate actions at four independent roots. Different representations do different work per state. Equal links explain most of the 97.4% drop from the selected baseline. Distinct costs or priors break symmetry. No timing or memory speedup is inferred.

The exact policy did beat degree with lexicographic tie breaks in 80 of 1,024 labelled five-vertex simple graphs under independent fair outcomes. On the path e-b-a-c-d it starts at b and costs 3.75 expected probes versus 4 for degree starting at a. After seeing that example we froze LOCAL.md. We tested a tie break preferring probes whose hits retire more degree-one neighbors. Among all 32,768 labelled six-vertex graphs, it improved 1,672, regressed on 42 and tied 31,054. The sum of excess expected probes above optimum fell from 16921/32 to 9901/32. The mean benefit was only 0.0067 probes per graph. It saved nothing on the four real workloads. We kept the simpler default. The initial stress.py experiment collapsed duplicate residual edges. local.py preserves labelled multiplicities as the actual workflow does. The five-vertex aggregate regret changes from 171/16 to 21/2. Both versions found 80 suboptimal cases.

## Why unresolved incidents matter

Independent adjudication traced three queue discrepancies and two load-guard discrepancies to exception types or literal message placement outside the precise frozen clauses. Separate probes found genuine behavioral differences in both load-guard candidates and a new diagnostic inconsistency in the reference queue validator. It leaked KeyError on six missing fields. Scalar ledger rows could raise TypeError. These are follow-up findings, with no retroactive score changes. See adjudication.md and adjudicated.json.

The editor then applied a two-file guarded batch to the actual maintenance line. The final revision also addresses the reviewer's remaining queue and rescue metadata cases and invalid method values. The direct validator still permits legacy nonflake rows. Rendering is unchanged. The prior revision fails the new regressions. CPython 3.11 and 3.13 passed 125 checks, with 124 passing and the known decoder skip on 3.14. The diagnostic package passed 17 local tests on all three interpreters plus independent checks on 3.13. Configured Vepo checks selected formatting only. Full CI was not run.

- Queue repair on vepo/maintenance-evidence-017fb0cb, Git 6a8dcdcb26153fd5a32cc6067fbed265a494b31a, Delta 41241376319e2a8ab7fd8d499c0388ef15b57a2505b27a6cab7dc2ae2338f00e. ledger-incremental.patch starts at 046e82d.
- Research on vepo/independence-studies-bc9a19e3, Git 808cd073c2bb500f57707697aadb33fb865295d4, Delta 659b6718bdb14ed0dba4495776ab856d4273270fb9fee21373388f850f7d5ab3. diagnosis-incremental.patch starts at f9a6afb.

Both local exports matched the tested files. Neither was pushed. The full patches start at d6036f2. The research tool binds a trusted caller's exact reference ID, environment digest and incident map. Replaying the old observations on the repaired revision was rejected for all four graphs. It cannot authenticate inputs or decide to merge.

## Cost and reproduction

From the prior coordinator cutoff at 03:02:08 through 03:16:12 UTC on December 19, 2026, the study recorded 8,390,245 raw tokens and 182,488 uncached input plus output tokens. The latter includes 12,271 authorship, 78,181 independent validation and review, and 92,036 coordination. The interval includes earlier packaging and excludes subsequent reporting and final replay. The 242 primary correctness subprocesses charged 28.407 aggregate CPU seconds with a maximum individual Darwin high water mark of 33,701,888 bytes. Solver runs, other verification, model infrastructure, complete storage and active human attention are outside those subprocess counters. Total resource efficiency remains unknown. The cost of validation dominates authorship here. Comparing these results to unrelated earlier tasks cannot establish an improving overall ratio.

Use a disposable environment with CPython 3.13, standard decoder limits and assertions enabled. The replay executes archived author code. From the extracted vepo-study directory run

    shasum -a 256 -c SHA256SUMS
    python3.13 -B wave7/reproduce.py

This verifies the protocol hashes, supplied receipts, both authors on small cases, independent oracle, pair and probe results, policies, lower bounds, optimized full decisions, ablations, synthetic controls, offline guarded edits and maintenance tests. The two large baseline state counts are recorded observations by default. Add --full-solvers to recompute them as well. The larger baseline can require several gigabytes of memory. Live Vepo collection requires the original store. Earlier reports describe earlier branch tips.
