# Missing chain replies

```lean
import PairAttempts
open Envelope Envelope.HistoryPairRetry
#check adaptiveLaw
#check sufficient
#check fixedLaw
#check batch
#eval attempts 5 2
#eval (queries 5 2 0 1 2).length
#eval HistoryPairRetry.read 2 1 0 1 2 [none,some false,some true,some true]
```

In HISTORYPAIRREAD.md the winner is known and the goal is its price. Here each attempt asks one legal chain comparison. A reply is either a truthful Boolean or explicitly missing. At most e attempts can be missing, at arbitrary positions. Every attempt counts. C bounds old shortest distances. For C below two, both strategies require zero attempts.

| With C at least two | Worst-case attempts | C = 5 and e = 2 |
| --- | --- | --- |
| Choose each chain after seeing earlier replies | depth C + e | 6 |
| Choose the entire list in advance | (2C − 2)(e + 1) | 24 |

Here depth C is the smallest b with 2^b at least 2C − 1. The counts are exact for the stated deterministic strategies across all admissible inputs. A known endpoint winner allows a smaller price range. The query lengths stay between one and 2C + 1, independently of the attempt count.

The adaptive strategy retries the current question. Erasing the first e attempts leaves all candidate prices possible. In a fixed list, two adjacent prices differ at exactly one length. Erasing every copy of that length makes the prices indistinguishable. Repeating each boundary e + 1 times suffices. The executable reader tests compatibility with the observed log, where a missing response has no truth value.

This model requires erasures to be signaled. Corrupted answers and inconsistent observations are outside its guarantees. Fixture tests supply ranked graphs and simulate missing responses.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryPairRetry.fixedLaw
python3.13 -B research/lean/historypairretry_controls.py
```
