# Sharp deterministic overhead for joint row and file availability

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. This generalizes causes126 to arbitrary sensitive incidence D. The [probe-commit literature](https://www.cs.toronto.edu/~bor/Papers/stochastic-matching.pdf) studies edge existence, matching rewards and stochastic arrivals. Here the unknowns attach to both endpoints and we must acquire all required evidence, including failures, against adversarial choices. The basic proof uses elementary edge covering on a complete rectangle. The added issue is discovering which edges are compulsory while paying for discovery.

## Certificate

There are n>0 revisions, p>0 paths, an unknown active row subset A and an unknown healthy file subset H. A single position reports disabled or, if active, file availability. On active healthy sensitive positions it also supplies a required private outcome. All other output content is already determined conditional on these causes, with known row-specific projections. All subsets possible in one stable epoch, private outcomes independently uncertain. Require all singleton outputs. Let a=|A| and E=D∩(A×H), k=|E|. Among active rows and all columns let F,G respectively count endpoints isolated in E.

For a>0 the exact instance certificate is

    C = n−a + k + max(F,G).

Every inactive gate requires its own probe. Every E cell must be observed, and each remaining isolated endpoint must be observed by an active position, since toggling that gate or file can change the outcome. Pair isolated endpoints and cover any surplus with any opposite active-side endpoint. When a=0 the certificate is n.

## A tight universal 3/2

Probe any D edge joining a fresh row and a fresh column until none remain. Remove the row on every probe and mark the column observed only on activity. Probe any remaining row with a known healthy D neighbor on that neighbor. Every remaining active fresh row is now isolated, since it has no D edge to either an unknown or a known healthy column.

Pair fresh rows with fresh columns, keeping the column after an inactive result. If columns run out first, test remaining gates anywhere. If gates run out first and any is active, test remaining columns at a known active D neighbor if possible, otherwise at any active gate. Acquire the outstanding E cells.

Each inactive row is charged exactly once. Each active probe outside E charges a distinct isolated endpoint. In the first stage it discovers an unhealthy column, in the second stage there are none, during pairing and surplus gate tests it discovers an isolated row, and for surplus columns it must discover an isolated column because an available D neighbor was preferred. Thus these probes count at most F+G. They also count at most max(a,p). Until one side is exhausted the noncompulsory active probes consume distinct rows and columns, and any subsequent surplus consumes fresh endpoints of just one side. Since max(a,p)≤k+max(F,G), total excess is at most

    min(F,G,k) ≤ C/2.

If every row has at most one D neighbor, each unhealthy fresh pair also accounts for an isolated row. Each remaining healthy incident row will see its compulsory position, and any column still fresh after the first stage has no active incident row (a row tested there could not have been active, and no row tested on a different D edge is incident). Pairing therefore covers exactly the residual isolated endpoints. This proves exactness in that regime, including column stars.

Two active rows, two paths, first row sensitive on both, second on neither. If the first probe uses the first row make its path unhealthy and the other healthy. If it uses the second row reverse these assignments. The sole compulsory position and diagonally opposite one form the unique size-two certificate, excluding the initial probe. At least three are necessary. This also lower-bounds worst-case vector positions by serialization. Sol supplied the same witness and an alternative upper argument using a threshold on failed columns. The shorter charging proof here avoids parity cases. Lean candidate: prove the two injections of the active noncompulsory observations plus the explicit 2×2 decision tree.

## Finite evidence

Python 3.13.12. Run nice -n 15 python3.13 -B test.py and game.py separately. For p=1,2,3,4 with n through 6,6,5,3 respectively test all multisets of D rows and all gate and file bits. 400,896 snapshots, 2,346,425 probes vs 2,331,838 certificate and 5,310,008 full. Eight tight, all 38,872 row-degree-at-most-one cases exact. For 258,244 cases with no empty D row, treating each D cell as private irrespective of file failure and the remaining cells as shared by column would cost 1,985,392 at that model's certificate, versus 1,509,671 here. Abstract counts exclude training and request round trips. Independent minimax uses subset-enumerated distinguishing sets plus compulsory outputs, finite branching over unknown activations, and postpones determined private-only reads. In 74 small layouts, 14,069 states and 23,941 branches it found 68 exact, five at 4/3 and one at 3/2. Private replies can be fixed arbitrarily by an adversary since their values carry no further information.

Next determine how few vector calls still permit a constant factor under arbitrary sensitive incidence. Full coverage per path in one call can force speculation at every private cell.
Evidence manifest SHA-256 3c1f98960b31fbba6e986a9a4c6bc240cf8b47d487f32ef1f99fcdaff8fe6596.
