# One workload bit changes which migration guarantees are possible

Run from the Slot with the dependencies in [SPELLING_SCHEDULE.md](SPELLING_SCHEDULE.md).

```sh
python3.13 -B research/possibility/spelling_bit.py
```

For the same 642 switches and exact byte-probe model, a single bit about the workload suffices to keep peak excess at most **758**. Every order using zero bits exceeds 758. The bit chooses which of two lookup algorithms to run. The order in spelling_bit_order.json stays fixed.

## What is known when

The two workload profiles are the counts of lexical call-like occurrences in the two pinned revisions, 65205 older and 90541 newer. Use raw counts mixed linearly with coefficients 1−t and t. The mixture parameter t ranges from zero to one. Length dispatch is free. Each lookup is stateless and must be correct on all byte strings. An algorithm may read one byte at a time and adapt to the observed values. No training or classification cost is included.

At budget k compare total probes with the minimum over all dictionaries with exactly k changes and all such trees, given t. Regret means the difference in totals. Maximize regret over all k and t, including both endpoints. The order must apply every change exactly once. The algorithm may change at every step. With zero bits the algorithm at that step must be the same for every t. With one bit it can also depend on whether t exceeds one half. This result assumes the bit is supplied. The counts are source proxies and this is a statement about the extracted dictionary, with no runtime or compilation inference.

## Upper certificate

A fixed tree has affine cost. The comparator, a minimum of affine costs, is concave. Therefore on an interval the excess of a fixed tree is at most its larger endpoint excess. For each prefix train two trees at the workload endpoints. Minimize the other endpoint cost as a tie breaker. If M exceeds either profile's total at full-length probing, optimizing M times the primary count plus the secondary count encodes this lexicographic objective exactly. The verifier uses integer arithmetic, recomputes the comparator by change-count convolution and replays both trees on the union of sampled strings at every changed length. Lengths with no candidate keys cost zero.

| Selected tree | Interval | Peak at its training endpoint | First peak step | Largest midpoint excess |
|---|---|---:|---:|---:|
| Older | [0, 1/2] | 758 | 592 | 439.5 |
| Newer | [1/2, 1] | 758 | 614 | 416.5 |

The midpoint comparator uses the sum of the raw profiles, divided by two. Either tree works at the threshold. The two endpoint peaks also rule out a smaller peak for this particular order even with full workload information.

## Why no zero-bit order matches

Let A(k) and B(k) be the two endpoint comparator totals. Any workload-independent algorithm meeting the cap has a cost pair (x,y) at each step with

    9x + 7y <= 9A(k) + 7B(k) + 16 * 758.

The left side counts probes of a single algorithm on the combined profile. It is at least the minimum for its dictionary at that profile. The right side uses separate endpoint optima. This distinction is essential.

Start at the newer dictionary. At reverse step d retain all possible masks of undone six-byte changes. A successor keeps the mask or adds one undone bit. For mask S exactly d−|S| changes have been undone elsewhere. Lower-bound the left side by the cost of an optimal combined-profile tree at the exact six-byte mask plus the optimal combined-profile total for all other lengths at that outside count. Use k = 642−d on the right. Allow new outside dictionaries and trees at every step.

By induction every valid full path survives this relaxation, including a policy that knows the entire order. At steps 94 through 97 the surviving mask counts are 2, 2, 1 and 0. Thus no fixed policy meets the cap. Survival alone would have been inconclusive.

Each of four scalar passes uses 73113 conditional assignment rows. The lower search charges 494227 local moves and 2618010 cost table reads. These operations verify a witness and a lower bound. They omit witness discovery and do not measure elapsed savings. Resource guard failures give no conclusion. The experiment does not certify that 758 is minimal over all one-bit orders.
