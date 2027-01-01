# Which sibling should I check first?

**Decision.** Keep this diagnostic opt-in. Test the two most plausible relationships on demand. The controlled experiment rewards the changed-binding heuristic, but it raised four benign warnings among seven flagged pairs. The available real histories do not establish an advantage.

## Constructed calibration

The fixture has 12 edits to a small Python program. There are 66 unique unordered pairs. One mutually exclusive edit pair is a conflict. We ran the other 65 pairs in four views, twice each, for 520 fresh Python processes. The base, each individual change and the exact combination all ran the same assertions. There were 51 clean pairs, 11 containing a solo failure and three combination-only failures. All three involve separate files. See [raw labels and rankings](controlled.json).

| Signal | Pairs flagged out of 65 | Combination-only failures among flags | Clean flags | Hit within first two suggestions |
|---|---:|---:|---:|---:|
| Random order | 0 | 0 | 0 | 20.7% |
| Same file | 2 | 0 | 2 | 19.3% |
| Same changed declaration name | 2 | 0 | 2 | 19.5% |
| Imports a changed module | 11 | 3 | 8 | 88.8% |
| Reads an imported binding changed by the other edit | 7 | 3 | 4 | 100% |
| Exact prior failure | 0 | 0 | 0 | 20.7% |

Each signal ranks flagged siblings first. The top-two measure averages over the six focal tasks with a failing sibling, in 100 reproducible random tie orders. The other options still consume a check budget even when there is no flag. The six directions correspond to only three constructed failures. Repeated tie breaking supplies no new independent cases. The exact-history control never saw a duplicate pair. It cannot estimate the value of learning from repeated failures.

**Useful suggestion.** One task returns an immutable mapping from load. Another mutates the result of load. Only the combination throws a TypeError. The changed-binding signal links the edits without a common path.

**Misleading suggestion.** A sibling also calls load but only reads its length. Length still works on the immutable result. Narrowing from modules to bindings still does not model what a caller needs. The next feature worth testing is an explanation of this distinction when somebody has already observed a failure.

## Historical check

[Click and Jinja archive](history.json) · [dependencies](deps.txt)

We selected the first six eligible merges in first-parent order in each of two pinned histories. All 12 had a common ancestor and edits to source on both sides. Each view ran two fresh copies of the same focused test file taken from the common base, checking the source import origin. That is 96 invocations. Five Click merge trees matched an automatic Git merge exactly and passed their focused checks across all four views. Direct imports flagged four of those five. Changed bindings flagged two. These warnings were unconfirmed by the selected tests. The other Click merge and all six Jinja merges had a Git merge conflict. We recorded their committed resolutions separately and excluded them from automatic-merge inferences.

This sample has **zero confirmed positive historical cases**. It supplies no real-world recall estimate and is biased toward changes maintainers chose to merge. The historical test checks one actual pair per merge, so it cannot rank alternative siblings. Neither the timing of the controlled fixture nor exact tree agreement establishes that a proposed integration is safe.

## Next experiment

Collect eligible same-base groups in an opt-in workflow. Count sessions that actually combine work. In a fixed sample, run base, solo and paired checks even for low-ranked siblings and separately report conflicts and unstable outcomes. Freeze the ranking before the checks run. Advance only if changed bindings improve time to a confirmed failure over a direct-import filter on independent projects with positive cases, without excessive warnings. Keep all required verification in place.
