# Merging with a compatibility promise but no receiver state

Keep the sender labels and toggle decisions of WARM. The binary operation now sees only the two labels. It must return the label of the sender union whenever there exists a receiver projection compatible with both inputs. Nothing requires correctness on other pairs.

## A distance-two lower bound

Take the intersection graph G of the distinct PORTS keys from WARM. A blind alphabet needs at least the chromatic number of its square, which adds edges between vertices with a common neighbor. This bound also applies to labels that distinguish multiple sender states with the same key.

Adjacent keys must differ already for assisted merging. For the remaining case let x and x' have disjoint receiver intervals but share a neighbor z. Choose y completing x and z, and y' completing x' and z. After merging both with z, the receiver state y union y' is compatible with both results, by taking unions of valid joint states.

The new keys differ. Since the original intervals are disjoint, some receiver job required by one is forbidden by the other. Otherwise the union of requirements would complete both. Say x requires it and x' forbids it. Then z does not require it, since z and x' share a completion. It remains required by x union z and is absent from the requirements of x' union z. Hence these outputs must have distinct labels by WARM. A blind merge with the same second operand forces distinct input labels.

A coloring of the square alone need not define an operation. For the ten-job alternating chain starting on the sender, the six sender prefixes have path compatibility. The sequence 1,2,3,4,2,1 properly colors its square. The first and last edges demand different outputs from input labels (1,2). blind.table checks an actual coloring by testing receiver distinguishability and every promised product for consistency. blind.contract greedily identifies classes when the new table is still well defined and checks the result again.

## Exponential separation

Take d independent alternating chains each starting and ending on the sender, with m ≥ 2 sender jobs per chain. Sender levels range from zero to m. Two levels can share a receiver exactly when they differ by at most one in every coordinate.

* Assisted union needs 2^d labels. Parities suffice and a unit cube is a clique.
* Blind promised union needs 3^d labels. A three-by-three-by-… grid is a clique in the square. Send residues modulo three and return the cyclic successor on unequal inputs in each coordinate. The promise guarantees this is the residue of the maximum.
* Global union needs (m+1)^d labels since every sender level has a different PORTS key.

These prices concern the same completion observer. The difference comes from where the input promise is available. With common compatibility guaranteed across a whole collection, successive merges preserve it, so any parenthesization of such a collection works.

## Verification

Run python3.13 -B -m unittest test_blind. Across 1,098 team assignments through four vertices, found 480 ordered distance-two witness triples and checked all resulting distinctions. Enumerated 14,548 label partitions through three jobs and additionally on four-job cases with at most five sender ideals. All 2,307 valid partitions respected the lower bound. Checked 30,940 compatible grid products through four dimensions with five levels.

At d6036f206787580a4b0f6d8548b43e1579589ecf take the alternating bands of OVERLAPS. Lower bounds are explicit cliques in the square. Upper bounds use complete checks on the partial tables.

| bands | even sender | odd sender |
| ---: | ---: | ---: |
| 2 | 64 | 7 |
| 3 | 114 | 42 |
| 4 | 36 | 33 |
| 5 | 34–36 | 299 |
| 6 | 537–539 | 58–60 |
| 8 | 74–97 | 40–43 |

Seven directions were exact immediately. In five, the greedy square coloring failed the product test. Safe identifications needed 4,597 candidate trials in total. All twelve ranges determine exact fixed bit widths. Each equals its WARM global width on this panel, even where the blind alphabet is strictly smaller. Exact alphabet sizes inside the five intervals remain unresolved.

Sat Dec 19 23:48:48 UTC 2026 parent d2f92efbc5d831978beebb22cafc9ce2352f1adfd930b385c89abd29946668b4 new 4c3dcbaf8fe501f92e3e935d4003ba706ad46122bf0bfd30f3fc82ad349c71c5 op 3460. Clean CLI MCP 2bb27f6. Verified 541 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 558 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol blind_review confirmed that proper square coloring alone does not implement a blind union. Next optimize actual notification count for monotone updates.

Evidence manifest SHA-256 ae35bf498500721dd72329a50cffc018fdefad49f0545ffe5b470510eca32276.
