# A fixed menu of pair observations on DAG histories

```lean
import StarPanelLoss
open Envelope Envelope.HistoryStarPanel
#eval (List.finRange 3).map (HistoryStarPanel.bit 0 2)
#check HistoryStarPanel.picks
#check HistoryStarPanel.separate
#check HistoryStarPanel.law
#check HistoryStarPanel.one
#check HistoryStarPanel.loss
```

Expose sites 0 through n. The reference has no edges. Alternative a adds just a → 0 for 1 ≤ a ≤ n. All edge costs are one. Each alternative preserves or improves every existing candidate cost. Only alternative a supplies a common candidate for the word [a,0]. This also witnesses failure of unrestricted substitution against the reference.

Use one ready operation per pair, checking agreement with the reference answer of absence. On alternative 2 the example compares equal, different, equal. These ordinary answers distinguish all n+1 keys. For the corpus in HISTORYCORPUSQUERYSHARP.md, faithful numbering by comparisons against the reference needs every operation in this menu.

Changing the menu changes the result. A single ready conjunction over all pairs distinguishes the demanded reference from every alternative. It gives the same answer on all alternatives, losing full key identity for n ≥ 2. Evaluating that conjunction can still require every pair test. The disposable fixture uses acquired ranks and parent data. The isolated graphs, synthetic edges, panels and cache are models.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryStarPanel.law
python3.13 -B research/lean/historycorpusdag_controls.py
```
