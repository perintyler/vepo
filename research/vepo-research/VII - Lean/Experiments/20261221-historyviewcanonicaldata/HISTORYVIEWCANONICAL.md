# Minimize the number of questions in a complete pool

```lean
import ViewCanonicalGraph
open Envelope Envelope.HistoryCanonical
#check HistoryCanonical.characterization
#check HistoryCanonical.minimumIDs
#check HistoryCanonical.rawMin
#check HistoryCanonical.redMin
#check HistoryCanonical.forward
#check HistoryCanonical.reverse
#eval rawList 2
#eval redList 2
#eval ((rawList 3).length, (redList 3).length)
```

Use `rawList` or `redList` to get a shortest complete list of legal words for the corresponding graph reader. These lists can replace the larger references in HISTORYVIEWPRINCIPAL.md. Count questions, including repetitions, with no bound on the length of an individual word. This optimization concerns coverage of centered classes. It makes no claim about adaptive query depth or the smallest validation sample.

Record each probe's Boolean replies in cube order. Remove constant rows and retain only the last question for each distinct remaining row. For these two readers every complete candidate pool must contain every one of those rows. A candidate may use entirely different words. The proof uses the order on masks to force the orientation of each Boolean split. For general readers, complementary rows can describe the same partition.

At width zero both lists are empty. At width two the counts are four raw and three reduced, and at width three they are eleven and seven. The minimum transfers to ID observations through equality of partitions for each legal word. See HISTORYVIEWJOINTBASIS.md for joint coverage.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryCanonical.reverse
python3.13 -B research/lean/historyviewcanonical_controls.py
```
