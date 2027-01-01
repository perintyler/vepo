# Evaluate both sides of a generated counterexample

```lean
import AnswerHidden
open Envelope Envelope.HistoryAnswer
#eval run 2 0 1 [[0,0,1]] [[7,3,1]]
#eval run 2 1 1 [[0,0,1]] [[7,3,1]]
#check absent
#check sound
#check law
#check fresh
#check collisionLaw
```

Arguments are the old cap, source allowance, target allowance, source list and target list. See the [certificate generator](HISTORYCERTIFICATE.md) for the graphs, schedule and query. The evaluator uses the same generator and returns the high report followed by the low report. Each contains the ordered maximal word, an optional raw (ID, cost) and an optional maximal (ID, cost).

For the first example both maximal words are [60,58] and both raw winners are ID 3 at cost 12. The maximal winner changes from ID 2 to ID 3 at cost 9. The second call returns none because transfer holds. An absent winner inside a report has a separate meaning, including the arity rule for words of length below two.

`ids` retains the ordered list and optional winner IDs. The theorem `law` identifies equality after this projection with the released observation relation. The theorem `sound` ensures that returned reports differ even after projecting away costs.

## Why fresh names matter

The semantic history row starts at exposed sites. A graph can also contain old edges inaccessible from every exposed site. For example, expose only 0 and compare the hidden edge 1 → 2 against an empty graph. The exposed rows agree. Append isolated vertices called 1 and 2. The semantic extension is separate from the exposed rows, yet reusing these labels in the physical graph makes the hidden edge observable. The high maximal list is [1] and the low list is [1,2]. Using 3 and 4 removes this spurious difference.

Every generator branch uses fresh IDs at or above the common exclusive vertex bound. This suffices to rule out such collisions. The walk proof then identifies actual paths after appending the printed parent edges with the semantic paths for the query.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryAnswer.collisionLaw
python3.13 -B research/lean/historyanswers_controls.py
```

The implementation uses the verified layered walk evaluator and can be expensive on larger graphs. The comparisons use synthetic edges and schedules. The disposable fixture provides rank labels.
