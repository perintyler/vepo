# How much is a reason worth?

Foundations F04, 2026-12-19. Exact worst-case number of configurations for the completed historical eight-choice fixture's **schema**, allowing the check tables to vary arbitrarily while holding scopes fixed. This is an offline model of oracle calls. The old 29 checks used named local predicates and a particular witness policy. The coincidence with a number below has no causal interpretation.

| Returned on every query | Single batch | Adaptive |
|---|---:|---:|
| Only highest priority | 96 | 96 |
| Counts by priority without check names | 29 | 28 |
| All named verdicts | 24 | 24 |

An exact histogram costs one fewer configuration with feedback. Keeping names saves four more. The result assumes equal per-configuration cost, exact stable labels, one call returning the selected response format for all three predicates, known legal state space, free computation and no errors. This need not minimize predicate calls or data disclosure.

## Model and historical evidence

The domain consists of 96 points (h,p,c,r,a,t) with three wire states h and binary producer, consumer, repair, adapter and telemetry flags. Each choice has an arbitrary fixed priority pass < unknown < fail from each of W(h,p,c,r), A(h,a), T(c,t). Predict the maximum everywhere. A core s=(h,p,c,r) has four corners (a,t). Use only the historical public space/final/evidence.json, SHA-256 e00b827fd1f3712fbd5da406ad52cb913a10dc35a8045c61c6ff02cb62a17990, fixture Git 27c916941fb56b581873a549a230f4c12c786fe6. The archive reports Vepo 0.1.0 with unknown build. No archived code ran.

All 256 masks were checked. The 64 simultaneous modern and legacy choices conflict. OR of the two producer proposals gives the shared producer fact. All 192 legal field tuples and check vectors agreed with the quotient into 96 states. The 90 passes, 26 unknowns and 76 failures count legal masks. The 24 named probes reconstructed every vector and the adaptive policy reconstructed every histogram using 27 probes on this instance. An injected disagreement between masks 4 and 8 defeats the quotient.

A second certificate uses the legal raw masks as a down-set. Subset inversion is triangular there. Every feasible monomial coefficient is fixed, while monomials on illegal subsets vanish everywhere legal. Thus maximum nonzero order equals minimum extension degree. For wire failure, global failure, unknown and pass these degrees were 5,5,6,6. Dropping the alias coordinate gave 4,4,5,5. Assigning zero to every conflict indicator vector gave 6,6,7,7 on the full cube. An encoding choice can obscure the actual degree. Local named scopes remain smaller than an aggregate certificate.

## Proof

**Maximum and named.** On an all-fail path any missing point can be the only pass by making each table pass precisely at its projection there. For names, every core must be queried on an all-pass transcript since W is unrestricted. Taking a=p and t=r once in each core covers all 24+6+4 named entries. This is a [variable strength covering array](https://arxiv.org/pdf/1901.05386). The new comparison concerns how much can be recovered when that response is coarsened.

**Histograms without feedback.** Write observations as sums of label unit vectors. One anchor per core plus one isolated difference per h and c suffices, since the five slopes A(h,1)−A(h,0), T(c,1)−T(c,0) transport all anchors. For a fixed design missing a core, vary W on it. Otherwise ≤28 rows give at most four comparisons to core anchors, each a linear equation in the five slopes. The scalar nullspace contains a nonzero vector with entries 0,1,−1. Indeed equations pin individual coordinates to zero or equate two up to sign. Select one unpinned consistent component.

Realize the A slopes as binary failure indicator changes in one world, and negatives of the T slopes in another. All unselected satellite functions are constant pass. Set W separately in each world to make its failure count one at each anchor. Counts agree on the entire design by the equations. Orient the component so some active satellite fails at a chosen anchor. There W passes in that world. Flip that satellite's bit alone and the maximum drops only in that world. This proves 29 for a fixed batch without assuming that real rank bounds apply to discrete labels.

**Adaptive lower bound.** Suppose a policy uses ≤27 rows. Return one fail and two passes on the first query in each core. At most three repeats are affordable if all cores are visited. Track two possible types of worlds, one with A always pass, one with T always pass. In both, each nonconstant satellite fails at exactly one endpoint. W compensates at each anchor. A repeat is fresh if it flips a relative to the anchor and its h has had no previous repeat.

While all repeats are fresh, answer according to a T-only world. Keep T constant pass until the first repeat flipping t. At that point make this c fail at its anchor t and pass at the opposite endpoint. This is consistent with earlier answers by choosing W for all cores accordingly. Keep these T values thereafter. Each fresh repeat can also be matched by a new A slope at its h, since its count change is −1,0 or 1. Use constant pass for zero. If a repeat is not fresh, switch **before answering** to that consistent A-only world, setting untouched entries to pass, and remain there. Now at least one h must have no a-changing repeat if all cores are covered. Its A may instead fail at one chosen anchor endpoint, with W adjusted in each associated core. The other endpoint of that chosen core loses its failure. No answer changes.

If all repeats stay fresh and t changes, at the first such repeat both worlds have W passing in that core and give opposite maxima at a cross corner. If t never changes, a T endpoint can be changed and compensated invisibly just as for an untouched A. Any uncovered core always allows W to change a maximum because both satellites can simultaneously pass there. These cases prove 28. The original constant-path proof of 29 failed because an adaptive policy can use the constraints implicit in anchor counts.

**Adaptive upper bound by finite certificate.** Take the same 24 anchors as for names. Within each (h,c) there is one core for each (a,t) anchor. Subtracting its histogram from a repeat reveals any chosen individual slope, their sum, or their difference by using respectively an edge, 00→11 or 01→10. Learn h=2 directly in one repeat. Three repeats suffice for the remaining two h and two c. Encode labels by (1,0),(0,1),(0,0), with the last count determined.

1. For each cell (h,c) enumerate both endpoint assignments and four independent W labels, 3^8 settings. Group by the four observed anchors. Of 3,502 possible profiles, 139 admit neither a sum nor a difference separating the local slope pairs. If any cell is easy use its separating test and two singles.
2. For two cells sharing a satellite, join by its exact endpoint pair. Test whether one admissible query splits these triples into classes each separable by one more query. If so a third single finishes. Of ordered hard pairs 265 survive. Transpose to treat the other direction.
3. Enumerate squares with all four adjacent pairs surviving. Of 967 squares there are 436 distinct sets of feasible four-slope vectors. For each set S, stop at size ≤1, else try every single, sum and difference, accepting a query only if all nonempty answer classes recursively succeed within the remaining budget. All succeed with depth three.

profiles.py implements this exhaustive reduction. policy.py constructs the tree directly from observed anchors. Independent end-to-end synthetic replay used all 90 assignments on the square with one of each priority per anchor and fixed extension to h=2. Twelve consumed 27 calls and 78 consumed 28. This is a finite decision-tree proof. The information model differs from [additive graph queries](https://www.sciencedirect.com/science/article/pii/S0304397510007632) in its fixed legal rows, arbitrary categorical tables and maximum-only prediction goal. No priority claim.

Blind Sol review proved 27–29 initially and found the constant-path defect. A fresh audit challenged fixing the T-only continuation after nonfresh queries. The switch above repairs it. See review.md. The next test is whether coarsening feedback and identifying equivalent states commute when observations depend on intermediate changes.

## Replay

Private F04-observer, Python 3.13.12, no randomness. Evidence manifest SHA-256 6edc188f5129b575808db0cce28841104a597da4c74a6ca9f8ec203ee2bd9f8e. Supply the completed historical vepo-study directory as H. Run here with pipe failure propagation.

    shasum -a 256 -c EVIDENCE.sha256
    python3.13 -B live_replay.py "$H" | diff - policy.txt
    python3.13 -B profiles.py | diff - profiles.txt
    python3.13 -B stress.py | diff - stress.txt

Read-only vfr-1219-foundations 576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a, Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6. Inherited Delta configured check exit 101. Formatting and Clippy passed. 62+2+1+7+6 passed then 20 passed and three failed in capture_off_isolation. Two explicit nested sandbox denials and one missing file. Later tests unrun. No Rust edits. Direct proofs and Python checks separate.
