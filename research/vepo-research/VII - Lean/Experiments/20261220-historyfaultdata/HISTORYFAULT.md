# Robust history agreement tests

Take an [irredundant list](HISTORYBASIS.md) S of size p for the bounded unit history requirement. The unknown policy Q is unrestricted. One attempt asks whether Q distinguishes a chosen pair of histories under contextual agreement. A true bit means it does. Across the entire run an adversary may flip up to f bits and replace up to e others by a visible erasure. Each attempt counts once. The decision must be correct on every permitted path.

| Strategy | Exact worst case when p > 0 |
| --- | --- |
| Adaptive | p(f + 1) + f + e |
| Fixed list on every branch | p(2f + e + 1) |

Both use zero for p = 0. For p = 2 and f = e = 1 these costs are six and eight.

Ask about the [printed pair](HISTORYATOMIC.md) of each item. The adaptive strategy needs f + 1 positive replies on each item. Retry an erasure or negative reply there. Reject on the (f + 1)st negative across all items. The fixed list repeats each question 2f + e + 1 times and requires at least f + 1 positives in each block.

## Why pooling cannot save attempts

Use S and its single deletions. One query can distinguish S from at most one deletion, even with arbitrary tests answered by the OR of the contributions from Q. A fixed list needs 2f + e + 1 differences per deletion. Otherwise the two inputs can agree on a transcript by erasing up to e differences and splitting the rest between their flip budgets.

In an adaptive tree, follow truthful answers on S. Start each deletion with f + 1 counters. Each answer consumes at most one counter, for the unique deletion it rules against. After p(f + 1) − 1 attempts at least one deletion can still mimic this prefix. S retains all f flips and e erasures. Keeping these last two inputs in contention can force f + e + 1 more attempts.

## Replay

```lean
import FaultLaw
open Envelope.HistoryFault
#check law
#eval (adaptivePrice 2 1 1, fixedPrice 2 1 1)
```

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryFault.law
python3.13 -B research/lean/historyfault_controls.py
```

The controls traverse Lean trees on simulated answers. The fixture acquires Vepo parent edges and ID ranks. Its corrupted replies are modeled. This theorem gives no failure statistics, native agreement implementation or time bound for computing a bit.
