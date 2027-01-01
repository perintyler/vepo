# One validation catalog across menus

```lean
import ViewMenuExamples
open Envelope Envelope.HistoryMenuCatalog
#check HistoryMenuCatalog.law
#check HistoryMenuCatalog.inclusion
#check HistoryMenuCatalog.optimal
#eval catalog false false 12
#eval catalog false true 12
#eval catalog true false 1
```

Fix a shortcut width and a set of permitted hit patterns. The catalog must validate transfer across arbitrary budgets for every legal word list whose reply distinguishes each permitted pattern from every other pattern. This is a requirement on a sample of inputs. The word lists themselves may vary.

The first Boolean reverses validation from menu keys toward identity to validation from identity toward menu keys. The second selects joint raw and reduced observation when true and raw alone when false. The last argument of the two-bit example is a bitset of permitted packed masks.

1. Include all permitted inputs.
2. In the forward direction, stop if none are permitted. In reverse, stop if fewer than two are permitted.
3. Among the remaining inputs, take both endpoints of each pair differing in one bit or incomparable by bit inclusion. For joint answers omit edges from zero to a singleton.

The selection is duplicate free. A list works exactly when it contains the selection. This gives a minimum by length even if the competitor uses a different error type. The joint exception follows because a collision from zero to a singleton would also occur at a permitted pattern. Each other required pair can be isolated as the only collision of a legal menu. The result concerns fixed menus identifying hits. See HISTORYVIEWPROTECTED.md for individual menu changes.

In the first two examples the permitted masks are 2 and 3. Raw replies require all four inputs. Joint replies require only 2 and 3. In the last example reverse validation with just 0 permitted needs only 0. The controls close bounded graph reply partitions under concatenating menus. Projected Vepo IDs supply a separate rank order.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryMenuCatalog.contrast
python3.13 -B research/lean/historyviewmenus_controls.py
```
