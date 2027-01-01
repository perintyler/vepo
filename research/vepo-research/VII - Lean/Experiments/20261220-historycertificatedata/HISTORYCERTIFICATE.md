# Reproduce a policy transfer failure

Use a source list T, target list S, source parent allowance m and target parent allowance n. An allowance bounds the length of each fresh vertex's parent list. The old interface cap k counts only exposed old IDs.

```lean
import CertPrint
open Envelope Envelope.HistoryCertificate
#eval atCap 2 0 1 [[0,0,1]] [[7,3,1]]
#eval atCap 2 1 1 [[0,0,1]] [[7,3,1]]
#eval run 1 2 [[0,1]] [[0,1]]
#check absent
#check minimum
#check empty
#check found
#check both
```

`run m n T S` returns none exactly when the implication holds at every cap. `atCap k m n T S` returns none exactly when it holds at cap k. The [deletion theorem](HISTORYCUT.md) identifies these universal tests with the corresponding tests over all finite DAG pairs or all bounded unit histories.

## Reading a returned pair

1. Take the [graph packet](HISTORYARTIFACT.md). Its IDs are the exposed vertices. The high and low edge lists specify finite DAGs with a single hidden edge deleted. The length of the ID list is the minimum exposed size of any counterexample.
2. Take the [probe](HISTORYPROBE.md). Its pattern belongs to S. Apply its fresh rows in order to each graph. Parents are either exposed old vertices or earlier fresh vertices. Each list has at most n entries.
3. Use the printed query on both graphs. It preserves the equality pattern of the selected word. Compare the ordered maximal lists, raw winner IDs and maximal winner IDs, including absence. At least one component differs. Every source pattern agrees under **all** allowed source continuations.

The first example selects [7,3,1] and prints [64,60,58]. Both maximal lists are [60,58]. Both raw winners are 3. The maximal winner changes from 2 to 3. The second example passes at cap two. The third uses a binary competitor to expose a score change.

For projected tests omitted labels are placed on a path from a retained tip to its old entry. This preserves the intended maximal order. The unary construction uses one fresh vertex per distinct original symbol. Across all branches the schedule has at most that many rows plus seven. No optimization of graph size beyond the exposed count, schedule length, query length or runtime is asserted.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryCertificate.both
python3.13 -B research/lean/historycertificate_controls.py
```

The controls evaluate the printed graphs and schedules by independent shortest paths. The proof in Lean establishes universal source agreement and the semantics of the generated target probe. The packet itself contains data. A disposable repository provides sample input labels, with no assertion that the generated graphs occur natively.
