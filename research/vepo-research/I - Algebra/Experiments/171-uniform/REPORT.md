# A single continuation for multiple independent authors

Given a finite family of nonzero executable guarded prefixes and targets (P_i,T_i), synthesize **one** executable X such that P_i X = T_i for every i, or prove that none exists. The continuation has no branch tag, log or hidden copy of the initial tree. Use the whole partial-function contract of GUARDS.md. This generalizes the one-view rewriting problem of DIVIDE.md and relates to [Nash, Segoufin and Vianu on determinacy](https://cs.uwaterloo.ca/~gweddell/cs798/a21-nash.pdf). Even when every individual rewriting exists, linear uses of unknown data and a shared occupancy pattern constrain the family.

**Theorem.** Simultaneous right division in this language is decidable constructively in polynomial time. No enumeration of root sets or permutations is necessary.

## Common region

Check individual solvability via DIVIDE.md. For each branch use its canonical full repair to compute the forced addresses of SUPPORTS.md. Take the prefix-minimal union F across cases. It must lie under each target's roots. Any solution must cover F. Check the union of possible intermediate slots comparable with F and the union of target leaves there. Each union must be an antichain at or below F. Output occupancy must agree in every case.

Why can we restrict attention to F? A solution imposing a larger region still needs a common antichain of input slots that accommodates every possible intermediate leaf on a target-accepted input. Its output occupancy is fixed. An intermediate or final leaf strictly above a forced root f would have to be unchanged, since changing it would make the ancestor forced instead. Uniform output occupancy would put that leaf above f in every case. This contradicts the case with a change or exact refinement at f. A new target root f absent from its prefix must already be a solution root, so a higher root is impossible there too.

## Intersect guards, then match equal columns

At an input slot, intersect allowed tests across cases.

* Outside the prefix region, the test must be exactly the target input test, including implicit absence.
* On known absence allow ANY or absence. On a known constant allow ANY, presence or exactly that constant.
* For a surviving prefix variable allow ANY or presence, unless the target refines it to an exact value. Then require exactly that value.

No other test can enforce a missing guard indirectly because intermediate variables are independent and occur at most once. Unlisted slots are forbidden. Prefer presence whenever available, maximizing the supply of usable values. Otherwise the allowed tests have no effect on which variables can reach the output.

A column lists the symbolic value at a fixed address across cases. Use a constant for an output column consisting entirely of the same constant. For every other output consume one distinct matching column from the presence-guarded input addresses. Compare references by their original names within each branch. Every output of a shared script is a constant or a single reference, so column counts are necessary and sufficient.

Enlargement cannot remedy a deficit. Any extra usable address outside the forced region is present across cases. Its value is unchanged on accepted inputs and cannot require refinement. If it supplies a nonconstant column, keeping the unchanged output at that same address consumes a copy of the identical column. Extra supply cancels with extra demand. The remaining mandatory nonconstant columns give the minimum number of references inside F.

## Executability

By REALIZE.md the only remaining obstruction is a single root retaining two or more references. If this happens, as many references are necessary even in a larger region. An executable solution must touch another root incomparable with F. Outside F this helper is already covered by every prefix, or an absent target root would itself have been forced. It must preserve the local contents in each case.

Intersect the target cones. Every path in this intersection lies below a deepest contributing target root. Enumerate those common cone tops outside the forced subtree. A strict ancestor leaf in any target rules out the cone. If a leaf occurs at the top itself, all cases must have one there and the top must be incomparable with F. Use a presence-guarded identity reference. Otherwise select a fresh child avoiding all endpoint and forced branches. It is vacant in every branch, so an empty guard is safe. This finds an alternative whenever one exists, including the case where a top lies above F and an unused sibling is available. Two roots now suffice. The code verifies executability and every composed equality.

## Evidence

Run python3.13 -B -m unittest test_uniform. A pilot incorrectly predicted a scratch obstruction when the prefix itself already guarded the parent. Four independent child roots sufficed. Retained this positive case and added one where the missing parent forces the obstruction. A complete 17-plan single-name two-constant table agreed on all 2,628 unordered pairs of individually solvable cases. A 117-plan two-name table agreed on 6,000 sampled pairs. In 1,565 seeded nested trials generated from a known common word the solver found a compilable witness.

For each non-overlapping window of the 249 first-parent jobs through d6036f206787580a4b0f6d8548b43e1579589ecf, allow every stopping position including the beginning and end. Target the whole window. Test one shared repair per maximal contiguous run of identical prefix roots and reject sharing across every adjacent boundary between runs. Both checks passed, certifying the minimum number of contiguous groups on this panel.

| window | individual cases | shared repairs | longest group | individual root entries | shared root entries |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 281 | 229 | 4 | 5,481 | 4,933 |
| 32 | 257 | 159 | 6 | 13,392 | 10,233 |
| 249 | 250 | 93 | 22 | 90,440 | 31,585 |

For one full window, net assignment entries summed once per stored repair fell from 90,053 to 31,441. These totals measure representation sharing under an atomic observer. A shared repair may perform more work on any particular branch. The results do not establish native time savings or minimum group count when noncontiguous grouping is allowed.

Sat Dec 19 21:42:02 UTC 2026 parent ca0a6d4542074cac90a54ccb317c4b9cdadb34c09176d454b65b73a1b962d277 new 607ef1ad4be20e8fc7e7aa8299e785c033530cc3a381f6657cb8769e74d41c20 op 3397. Clean CLI MCP 2bb27f6. Verified 436 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 454 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol uniform_review checked ancestors and scratch. Next grouping complexity and timeline duality.

Evidence manifest SHA-256 44152c4bc6039adb8315e0847057e44e5e0d5c2961ea36c74357dd87f8aec42a.
