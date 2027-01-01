# Least touched region for a repair

Given executable P and target T, DIVIDE.md decides whether a second author can implement P X = T using only the poststate. Here minimize the set of paths comparable with any root of X, ordered by inclusion. This observer describes the region the primitive script can affect or constrain. It does not count physical reads, assignments or validation probes. Compare [Nash, Segoufin and Vianu on determinacy and rewriting](https://cs.uwaterloo.ca/~gweddell/cs798/a21-nash.pdf). We ask for the smallest region of an executable rewriting after determinacy has been established.

For finite antichains, inclusion of comparable regions is equivalent to each smaller root lying at or below a larger root. Necessity uses a fresh branch under any root failing that test. This holds even with shared strict ancestors.

## The forced part

Assume a solution exists. Begin with the canonical repair X₀ = section(P) T. Its roots are T's. Compute F as the prefix-minimal union of

* every T root absent from the roots of P,
* all paths in X₀.updates(), including removals,
* every address holding a variable from P whose value is refined to an exact leaf by X₀.

Every solution covers F. The first clause follows from the prefix-minimal union law for composition. Outside the first clause only common roots matter. Here the intermediate occupancy is fixed by P. Every differing assignment changes that address on some accepted input. Distinct surviving variables can vary independently, and a refined variable is already treated as exact by the update comparison. An unchanged output may still require testing a refined variable. Changing just that value preserves P success and changes target acceptance. The repair must act on the address since P retained only one copy. In each case the address must lie at or below a repair root. Merely touching a strict descendant of an occupied leaf would fail.

Restrict both rows of X₀ to paths comparable with F and use F as roots. No row entry can be a strict ancestor of a selected root without itself being selected or covered. An intermediate leaf above a changed descendant would have to be removed, and dually for an output above a changed descendant. A retained variable crossing the boundary would change its original or target address and so both ends are covered. On omitted common regions the prefix supplies the appropriate state and no further test is required. New regions remain intact. Thus the restriction still gives T after P. The implementation also checks canonical equality.

## When a least region fails to exist

If the restriction is executable, it gives the least region. By REALIZE.md the only exception is a single root retaining at least two variables. Such a root must be a new T root. A selected change or refinement at the root itself would give a row with a leaf there and thus at most one survivor.

Every executable solution now needs an additional root outside this forced subtree. The forced root must itself occur by the composition rule. Within it two unknowns must survive, since target outputs there require their distinct values. They cannot be supplied by untouched files outside. The only available additional regions lie under common P,T roots.

* With a single common root occupied by a P output leaf **at that root**, any strict descendant access would fail. The root itself is forced. Add it to F and restrict as above for the least executable region.
* Otherwise two distinct common roots or two fresh child branches under one unoccupied common root provide alternative storage. If a common root is occupied, choose that root itself. Restricting X₀ to F plus either choice gives two valid executable repairs. The intersection cannot cover an additional root, so there is no least executable region.

The original executable X₀ ensures that at least one common root exists in this exception. supports.solve returns None for nondivisibility, otherwise the forced addresses and a repair, with a second incomparable witness precisely when no least region exists.

## Checks

Run python3.13 -B -m unittest test_supports. All 1,303 solvable pairs in the 117-element nonzero flat table had the predicted least support against every enumerated solution. Also checked 4,830 generated nested products and eight executable witnesses for the exceptional family.

For 249 first-parent jobs through d6036f206787580a4b0f6d8548b43e1579589ecf, split each non-overlapping window at all internal job boundaries. Compare the canonical repair, original suffix and least repair. Each row aggregates alternative problems, not a single execution.

| window | splits | whole repair roots | original suffix roots | least roots | least net assignments |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 217 | 7,721 | 4,338 | 4,338 | 4,338 |
| 32 | 241 | 21,702 | 12,626 | 12,626 | 12,626 |
| 249 | 248 | 107,136 | 90,008 | 90,008 | 89,628 |

No split had a strict improvement over the existing suffix footprint. At full width there were 380 more root obligations than final assignments. Net writes alone cannot certify equivalence. These figures count declared root addresses. They give no direct bound on the number of native verification reads needed after a trusted prefix.

Sat Dec 19 21:37:26 UTC 2026 parent 51945c4b3fca3fab81e000653418f608ca0a3ade1887301a474dfd43ef2205f3 new ca0a6d4542074cac90a54ccb317c4b9cdadb34c09176d454b65b73a1b962d277 op 3395. Clean CLI MCP 2bb27f6. Verified 430 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 450 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol supports_review probed scratch descendants. Next uniform repairs across branches.

Evidence manifest SHA-256 a56388100101bb3365bffda97f3b604a4757f6d2fd224ff04202ff605db9e0ae.
