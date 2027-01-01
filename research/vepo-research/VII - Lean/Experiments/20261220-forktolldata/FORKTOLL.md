# Long visible crossings force more positions

The [two groups of distinct tips](FORKEXIT.md) give a lower bound of 2N. Under the same hypotheses, an old path through hidden ranks can force the raw word to be longer. This result counts occurrences, including repeats.

Let y be any visible destination. Choose k hidden interior ranks from B through B+k−1, with k<h and B+k≤T. Write β=1 if i<y and β=0 otherwise. A fixed separating question requires at least

    N + max(N, k+β)

raw positions. This holds even with both exact comparison records. With room above B for h−1 ranks, the path term is h if some port follows i in rank order, and h−1 if all ports precede i. With less space, use min(h−1,T−B) for k. Other rank gaps may support further witnesses.

## What changes

Start from the direct-parent model and insert a path of k+1 edges from another port x to y. All maximal inputs of a successful question must be fresh, so the list stays fixed. Only y can give a winning answer previously unavailable. New internal vertices lose any tie to i, and other columns cannot improve.

A position misses y if y is absent from its nearest visible set on the original model. For either comparison to change, its length must be at least its number of misses plus k+β. At least N raw positions miss y. Those comprise singleton witnesses to each of the other N−1 ports and a surviving tip missing y. The reduced list has at least one miss and leaves at least N raw positions out. Therefore if N+k+β raw positions suffice, only the raw comparison changes and it has exactly N misses.

## Run

```lean
import TollPrice
open Envelope
#check ForkToll.limit
#check ForkToll.onlyRaw
#check ForkToll.interval
#eval ForkToll.cross [2,3,4] 2 4 5 1 3
```

For ports 2,3,4, target 1, h=4 and T≥8, this inserts 2→5→6→7→4. A successful call needs seven positions. For target 5 and B=6, the earlier endpoint 4 wins a tie, so this argument only forces six.

```sh
python3.13 -B research/lean/library.py check Envelope.ForkToll.interval
python3.13 -B research/lean/forktoll_controls.py
```

The existing general construction uses N+max(N,h+1) positions. The controls test a shorter proposal using a shared chain and alternative paths from middle tips. The printed examples meet the lower bound against the chosen rivals. They leave a universal upper proof open. Redundant parent edges are allowed. Vepo supplies old fixture parent edges and ID order. Injected paths and the joint answer are simulated.
