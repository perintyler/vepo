# How many jobs must the scheduler control?

Fix a base precedence order P and a nonempty accepted schedule language inside its extensions, given by the complete maximal orders of CONSIDER. Select a subset S of jobs and prescribe their relative order. Require at least one execution, and require every compatible execution to be accepted. Other jobs may interleave subject only to P. Minimize |S|.

It suffices to solve separately for each maximal accepted order Q. Indeed the closure of P and the chosen sequence describes one sufficient order, so must contain some canonical Q. This argument would be unsound with an arbitrary union before saturation.

## First and last added edges

For each cover x < y of Q absent from P require a selected a at or above x in P and a selected b at or below y in P, with a before b in the controlled sequence. For necessity, take a path proving x < y in the combined order and use the tail of its first added edge and head of its last. Sufficiency is transitivity.

Branch on pairs of witnesses starting with Q as the required order. Add a < b and close transitively. Reject cycles. When all demands are met, project any total extension onto the selected jobs. This projection alone with P ensures every Q cover by the witness argument, even though Q was used during the search. Conversely a valid control sequence extends together with Q and supplies choices for every branch decision. Partial orders on S cannot lower minimum support because any extension on S of a valid global execution would suffice. They can affect depth.

controlset.minimum initializes with direct endpoints and prunes by packing disjoint domains of still missing left and right witnesses. It may also use an already selected pair if its orientation follows in the current closure. An exhausted budget returns a feasible incumbent flagged inexact.

## Hardness at height two

For a nonempty set cover instance covering the universe, create x_i and y_i per element, a_j per set and one b. In P put x_i below a_j for memberships and b below all y_i. In Q add x_i below y_i. These are exactly the new covers. A k-set cover gives k+1 controlled jobs by placing the chosen a jobs before b. Conversely at least one right endpoint is needed. Each left witness a_j selects its set, and a left witness x_i can be replaced for covering purposes by any set containing i. The optimum is exactly one more than the set cover number. This proves NP-hardness even for one target order of height two over a height-two base. A sequence is polynomially checkable for an explicit canonical family.

## Evidence

Run python3.13 -B -m unittest test_controlset. Through four labeled jobs enumerated all 3,306 comparable pairs of orders and 120,126 candidate subsequences. Direct containment of all compatible extensions matched every minimum. In 324 cases direct cover endpoints overestimated the cost.

On d6036f206787580a4b0f6d8548b43e1579589ecf use the minimum message languages in CONSIDER. Every returned subsequence was closed with the original precedence and verified to imply a maximal accepted order. A representative realization reproduced the optimal notice count and original guarded plan. Direct is the smallest direct-endpoint count among maximal orders. Height and lost pairs describe the returned witness only.

| teams | assignment | updates | direct | selected | states | exact | height | lost pairs |
| ---: | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| 2 | bands | 3 | 5 | 5 | 1 | yes | 164 | 100 |
| 2 | random | 104 | 25 | 23 | 22 | yes | 183 | 423 |
| 4 | bands | 12 | 5 | 5 | 1 | yes | 164 | 67 |
| 4 | random | 188 | 32 | 26 | 79 | yes | 184 | 1190 |
| 8 | bands | 22 | 14 | 14 | 4 | yes | 168 | 285 |
| 8 | random | 235 | 22 | 18 | 23596 | yes | 179 | 1006 |
| 16 | bands | 44 | 22 | 21 | 100000 | no | 186 | 716 |
| 16 | random | 263 | 7 | 7 | 2 | yes | 166 | 237 |

The sixteen-band case hit its search cap. With four random teams controlling 26 jobs rather than the direct 32 is possible, but this sequence loses 1,190 of 2,805 incomparable pairs. Controlling fewer jobs can cost much more parallelism. This suggests imposing only the selected witness comparisons.

Sun Dec 20 01:02:45 UTC 2026 parent 02644b56db92d03d66014c7ef2f3fb83231bf20b4b5cba7194d5e08f8a51d77a new f6b9c231a005fad25935442f05e618dfdc075352ca3babce777db4f2affe862a op 3492. Clean CLI MCP 2bb27f6. Verified 601 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 622 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol controlset_review confirmed witnesses and supplied set-cover hardness. Next close the cap and optimize new comparisons.

Evidence manifest SHA-256 865eb91109d3865eb486fca4754a73c35e2a560ffc3dcf62f2bf470af5141f2d.
