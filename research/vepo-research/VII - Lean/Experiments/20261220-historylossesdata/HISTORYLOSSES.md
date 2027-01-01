# Separate missing replies

```lean
import LossesLaw
open Envelope Envelope.HistoryLosses
#check three
#check capacity
#check sufficient
#check law
#check contrast
```

Keep the common chain question and known old winner from HISTORYPAIRED.md. Each history now returns its own Boolean or a missing reply. The two sides have separate worst-case allowances e and d. Both can be missing together. This model permits decisions based on a partial reply. The bounds require no independence in the probabilistic sense.

For C at least two, the exact worst-case number of paired attempts is **depth C + e + d**. Here depth C is the smallest b with 2^b at least 2C − 1. For smaller C no attempts are needed. Discarding a partial response and retrying attains the bound. If C = 2 and each side can lose one reply, the worst case is four attempts. A single joint erasure in HISTORYPAIRED.md costs three attempts in total.

Three ordered prices explain the lower bound. Consider the middle against itself. A common threshold can distinguish a lower price on the left or a higher price on the right, never both at once. The adversary erases the discriminating side while it can. Each rival needs a successful comparison after that side's erasures. Above this base case, each honest diagonal step can at most double the number of distinguishable prices.

This is a uniform result over the price domain. In small games with exactly two possible prices, saving each side's first answer gives a better bound. The three-price argument does not extend to that smaller promise. The tests also use a ranked Vepo fixture with synthetic missing replies. No claim of a native protocol.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryLosses.law
python3.13 -B research/lean/historylosses_controls.py
```
