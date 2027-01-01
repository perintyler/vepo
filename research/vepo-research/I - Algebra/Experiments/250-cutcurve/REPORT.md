# An independent check of weighted ancestry optimization

A proof input is just a list of feasible route witnesses for the cost pairs. The checker can also refute a portfolio by returning an uncovered route. It has no dependency on CONDITIONAL's dominance code. We seek coverage of objective **values**, so ties may be covered. All weights are nonnegative integers. The file-union equality test is mandatory on witnesses and any reported counterexample.

## Lower bounds conditioned on the actual prefix

Use the [abstract interpretation](https://www.di.ens.fr/~cousot/COUSOTpapers/POPL77.shtml) of STAIRS in reverse. After filtering forbidden files, at each vertex compute a span curve and a curve for every possible prior mask M. The latter bounds the largest weight of a suffix chain starting with a job that overlaps M, allowing the zero choice. For the span coordinate the first job is unrestricted, including jobs with empty masks. Ignore required coverage for this pass. For a leading edge e with duration w and mask m, pay w from the budget. Either skip it in the chain, or if allowed take w plus the child curve for m. Maximize between these alternatives and minimize independently over outgoing arcs. No feasible continuation gives infinity. The sink accepts every nonnegative budget with value zero. This recurrence is monotone and bounds every allowed suffix by induction.

At an actual prefix with height H and per-job finishes F(t), use the maximum of

* H,
* the remaining span curve,
* F(t) plus the remaining curve for the footprint of t, for each prefix job t.

Any crossing chain splits at its last prefix member. For exact suffix quantities each concatenation is attainable when the suffix component is nonempty. Empty choices contribute only a prefix finish. This proves equality for any specific suffix with its exact quantities, hence a safe lower bound after relaxation. It suffices to keep the latest finish per identical nonempty mask, since such jobs are serial. The running height separately accounts for empty jobs. Sol cutcurve_review verified the split and budget reasoning and cautioned that per-file compression could weaken a bound based on whole masks.

## Why finitely many tests suffice

Direct replay gives the least witness span D(W) for each work budget W, infinity until a witness is available. At each prefix of work P compare D(W) with the lower bound at remaining budget W−P. On an interval of constant D, the lower bound is nonincreasing. Test just before each strict drop of D and at infinity. An infinite D requires an infeasibility proof there. A successful inequality D ≤ bound covers every completion with work in that interval, by applying the inequality at its actual work. Pass only failed tests to children. At the sink all tests are exact on a feasible path, so an outstanding test supplies a counterexample. Exhaustion without one proves coverage. Overflow is inconclusive. Worst case exploration can still enumerate every path.

## Results

Run python3.13 -B -m unittest test_cutcurve. On 18,992 OPSPAN queries with 58,010 brute paths both variants accepted every complete witness set. Removing each Pareto value in turn gave 12,709 incomplete sets. Every returned counterexample was a real route uncovered by the surviving witnesses. Complete checks totaled 52,027 prefix transitions across both variants.

For d6036f206787580a4b0f6d8548b43e1579589ecf, both traversal directions independently certified the eleven values from CONDITIONAL, including (5,758, 4,792) and (5,848, 4,741). The forward prediction of at most 10,000 prefix edges failed.

| Search | Prefix edges | Interval probes | Closed prefixes | Crossing reads | Curve entries charged |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 14129 | 30420 | 9720 | 1431889 | 1378112 |
| Reverse | 26083 | 45888 | 11418 | 875584 | 924234 |

Dropping just the crossing tests made **both** searches hit the 50,000 edge allowance. Curves count shifted entries, finish entries and binary merge inputs. The table excludes graph setup and witness replay. One crossing read includes a budget search. These proofs avoid enumerating 182,110,318,508,714,400 routes but still cost many more operations than one execution. They certify the supplied weighted graph. The typed-tree embedding, guards and index costs require the separate ANCESTRAL and CONDITIONAL checks.

Next ask whether a small subset of tracked files can preserve all job precedences on all alternate histories, permitting reuse across many objective choices.

Sun Dec 20 02:21:56 UTC 2026 parent d534b39bba047e0d58e477ece51b6b2f1b72ab22b2725ef4d13ea985681d2e44 new 85a0397ad5ae8b3b6fbb59bef3d33b5d5b200c252bf68a6f95b3a927b667c5c0 op 3529. Clean CLI MCP 2bb27f6. Verified 673 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 698 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol cutcurve_review verified the crossing split and integer endpoint argument. panel.py reads witnesses from 248-conditional/panel.txt. Next universal file projection for route posets.

Evidence manifest SHA-256 974d84b21b37cc9ef2266bd1efbfd2859ee9accf774b93a0ef48782cd0e64d6d.
