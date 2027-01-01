# Positive guard evaluation on explicit registered rows

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Conditional on the same pinned DFA, immutable input and complete authentic scanner list as split206. [FastBit](https://sdm.lbl.gov/fastbit/doc/html/index.html) uses bitmaps to combine predicates. Here each row bit persists through variable-length scanner transitions on multiple byte columns. The construction computes only registered points in a product domain. Unseen coordinates require fresh binding and checking.

## Predicate equality

For an authentic expected invocation fix entry mode and offset. On the aligned NUL-free ASCII domain each byte read is at the current offset. Each continuing transition on nonzero advances one. At EOF the transition can change state without advancing. Hence all observed bytes through the final stopping transition lie in the inclusive entry-to-stop interval, with the common EOF sentinel if applicable. If a row agrees with the pivot on this interval, structural induction on the finite pivot run gives exactly the same state sequence and returned fields. Mark position alone would be inadequate.

Intersect the live row set with equality masks for the pivot's varying columns in this interval. Apply the preceding lemma to that intersection. For all remaining rows group by next byte at the current offset. Disjoint masks cover each active branch exactly. Carry state, offset, token start, mark position and symbol, with initial token start at entry and absent mark. Update from the pinned transition table including skip and stationary EOF. Induction on steps identifies the state of every surviving row with its scalar state. At stop compare token start, stop, mark or absence, normalized main symbol (exact keyword), success and failed main character. For membership only one may reject on continuing through a nonzero byte at the expected stop. This implies a later cursor. It does not give the actual key for partitioning. Cache only complete actual returns, per entry state and offset, in disjoint row masks scoped to this one dictionary and recipe.

For each invocation the compiled diagram in boundary188 tracks token equality and last-mark equality as booleans, reset by each corresponding update. Its terminal checks match these scalar comparisons. Therefore the masks and compiled guard accept exactly the same registered rows. Induct on the outer invocation list, removing the first mismatching rows permanently. Early exit with the authenticated pivot alone is valid. This argument permits overlapping intervals and does not require equal intermediate paths. The conjunction lemma on finite masks is a Lean target. It assumes scanner control and compiler definitions, not a new whole-parser proof. Parser equivalence still depends on refresh197. Sol highlighted nonrectangular agreement such as 00 and 11. Our byte branches always intersect actual row identities, preserving joint substitutions. Independent one-column tests would lose this property.

## Differential test

Python 3.13.12. Run test.py "$T/refresh197-2" with split206 evidence. One pass, 8662 pivot/row checks and 95063 counted mask operations besides construction. The frozen corpus supplied all eligible pivots, including eight singleton controls. Four mixed pivots each received 800–803 rows including single-byte and seeded multiple substitutions. Acceptance matched the compiled diagram, scalar and slice-cache evaluation, clipped cursors and full actual keys. Perturbations exercise early, late, equal-stop, keyword and failure differences. This test checks guard equality on mutations without claiming their native diagnostics.

| family | raw replay steps | diagram compiler | slice memo | clipped masks without memo | full cached masks |
|---|---:|---:|---:|---:|---:|
| mixed all 64 pivots |545280|34848|6184|3072|286|
| homogeneous 32 pivots |256000|14368|40|1920|80|
| 803 rows one pivot |96696|22367|3461|1888|1995|
| all |1302330|172503|20610|13805|8756|

All-pivot rows are stress tests with cache amortization. Real discovery uses far fewer pivots. For the 803-row case full masks require 100375 build positions, 1139 column masks and 8978 replay intersections. The 64 mixed pivots use 8000 build positions, 139 masks, 8288 scan checks and 435 replay intersections plus 2592 equality tests and 946 cache tests. Clipping and memoization are separate changes. No overall runtime inference. Next integrate explicit positive evaluation, capture the physical savings and compare both strong scalar and full-product controls.
Evidence manifest SHA-256 003b54adcf623b77b508f1222efd5763e1917f7e1d670fdc6b921d7bd35edf68.
