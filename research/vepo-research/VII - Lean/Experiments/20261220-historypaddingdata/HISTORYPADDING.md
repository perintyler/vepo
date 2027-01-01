# Exact fresh budgets for unary histories

```lean
import PaddingLaw
open Envelope
#check HistoryPadding.law
#check HistoryPadding.filtered
#check HistoryMutual.candidateLaw
#eval HistoryMutual.candidate 1 [0,0,1] [0,1]
#eval HistoryMutual.candidate 2 [0,0,1] [0,1]
#eval HistoryMutual.candidate 2 [0,1,2,3,4] [0,1]
```

For any two pattern policies, any fixed old cap k and any finite source fresh budget d, the following test is necessary and sufficient for universal transfer on bounded unit rows. Both sides allow at most one parent per fresh vertex, and the target has no fresh count limit.

Take every mixed projection w onto at most k sites of a target pattern or a subset of its ordered deduplication. For each w some source pattern u must fit into d plus the number of distinct sites in w. Count distinct symbols when testing fit. That same u must pass at least one test below.

* Relabel all occurrences of each source symbol together to obtain counts proportional to w, using a nonempty input.
* A nonempty word proportional to w has length at most d and at most the number of distinct symbols of u.

The examples return false, true, false. The last source has too many distinct names even though two entries reproduce the target ratio.

## Building the filtered probe

Use up to d distinct source symbols as fresh vertices, in first-occurrence order. Give each position of the short representative its own fresh tip. Place spare fresh vertices on a chain between the first tip and its old root. Assign the remaining source symbols to distinct old sites in the representative. There is room by the fit inequality and equality of support.

All fresh tips survive. Every extra fresh vertex and every assigned old site is reached from a tip. Thus filtering leaves exactly the tips in order. The new path lengths add the same total to every feasible old score. At least two tips survive and share no fresh candidate. The winner ID, including absence and ties, gives the required old observation.

The other branch uses HISTORYALIASES.md. Necessity uses HISTORYMUTUAL.md. Check all projections before concluding transfer. DAG minima can differ as in HISTORYACYCLIC.md.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryPadding.law
python3.13 -B research/lean/historypadding_controls.py
```

The fixture control takes a graph and rank order from Vepo and adds synthetic extensions.
