# Shortest question with only two labels per port

Fix the [distinct-label budget](FORKREPEAT.md) at 2N. Count raw positions. In Space with B≤T write C=min(h,T−N) and m for the number of ports ranked after the target i. Capacity includes i itself.

| Condition | Lower bound | Uniform repetition |
|---|---:|---|
| C≤N | 2N | exact |
| C>N and m=0 | N(C−N+1) | exact |
| C>N and m=N | N(C−N+2) | exact |
| C>N and 0<m<N | N(C−N+1)+m | N−m extra positions |

`ForkWeight.bound` applies to every question separating the model from every admissible negative. `uniformPrice` proves both directions where indicated for that comparison and for deciding senses. `transfer` reduces the remaining mixed case to supplying a witness.

## Why repeating surviving tips is expensive

At the distinct limit exactly N labels survive reduction. Each omits one port among its nearest ports on the model, a different omission for every survivor. Every removed label is uniquely nearest to a single port.

Each port costs one less than the target at each surviving tip that includes it. To keep that port from undercutting the target on the reduced list, its single omission must cost at least N above the nearest distance. Otherwise adding an earlier hidden parent shared by a pair would fail to change either observation.

Suppose C>N. For each destination y charge zero to each tip where y is nearest, N to a surviving omission and one to other misses. A new route improving y on a length-C crossing costs at least C−N more on one occurrence. Since the reduced observation cannot change on that crossing, y must win the raw comparison. If y follows i it also needs a strict advantage.

Across destinations every occurrence contributes at least N−1, and every surviving label contributes at least one more. Summing and cancelling gives the bound. This allows arbitrary repetitions of the survivors.

## Replay

```lean
import WeightExact
open Envelope
#check ForkWeight.bound
#check ForkWeight.uniformPrice
#eval [1,3,5,7].map (fun i => ForkWeight.minimumLength [2,4,6] i 5)
```

The bounds are 12, 11, 10 and 9. For each order the controls enumerate six multiplicities between one and four and challenge the unique minimizer of those inequalities on 37 graphs. These mixed tests give finite evidence. Only the old ID ordering and parent edges of the disposable fixture come from Vepo. The probes, winner computations and inserted paths are modeled.

```sh
python3.13 -B research/lean/library.py check Envelope.ForkWeight.uniformPrice
python3.13 -B research/lean/forkweight_controls.py
```
