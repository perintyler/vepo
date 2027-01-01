# Find an indispensable missing acquisition

```lean
import BranchDiagnosisLaw
open Envelope Envelope.HistoryBranchDiagnosis
#eval report HistoryBranchCorpus.sample
#eval report (HistoryBranchCompact.seed (fun i : Fin 3 => decide (i.val = 0)))
#check HistoryBranchDiagnosis.linear
#check HistoryBranchDiagnosis.law
#check HistoryBranchDiagnosis.necessary
#check HistoryBranchDiagnosis.newEntry
```

Use report for reduced, joint and raw in that order. For a single diagnostic call find with mode none for reduced, some false for joint and some true for raw. A result of none means that the interface passes the universal recognition test. A result of some t gives one missing pattern that **every** successful fixed-hit augmentation must contain. Acquiring it alone may leave other gaps.

The candidate list starts with complements of successful hits, followed by one-bit neighbors of successful entries. With h hit occurrences, a successful acquisition occurrences and n coordinates, its length is h + a·n, counting repeats. This bounds the number of candidates. Each test can itself scan the corpus and coordinates.

A demanded flip is a neighbor of a successful entry. For missing incomparable patterns, consider a walk from such a pattern toward the complement of the hit, setting bits to the complement one at a time. Already changed bits stay changed. Both directions of disagreement therefore persist. If the complement is present there is a missing pattern next to an acquired one. Otherwise the complement itself is missing and incomparable.

For hit 1 at width three with all its flips acquired, the returned list is [none, some 6, some 6]. All hit neighbors were already present. The direct scan exceeded the 45-second control limit on the wide batch. For those examples the control first runs the compact check in HISTORYBRANCHCOMPACT.md and searches only on failure, justified by law. The small controls exercise find directly.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBranchDiagnosis.law
python3.13 -B research/lean/historybranchdiagnosis_controls.py
```
