# Exact length with a fixed fresh-rank cutoff

The [one-call price](FORKLADDER.md) can use every available rank below T. It needs no extra interval above B. For N distinct visible ports and h allowed hidden ranks including the invisible target i, set C = min(h, T−N).

| Rank order | Minimum raw positions | Once h ≥ T−N |
|---|---|---|
| Every port precedes i | N + max(N, C−1) | max(2N, T−1) |
| Some port follows i | N + max(N, C) | max(2N, T) |

The exact price assumes at least three ports, h≥2, and room for a hidden rank earlier than i. Ports and i are below B≤T. Every visible-origin walk ends below T. The old graph is a unit parent DAG and every hidden edge endpoint, including allowance for i, counts toward h. This is the same fixed one-call problem as before. Every integer rank below T is available unless already assigned. A rank can be a parent of a smaller rank. Realization as native content IDs is outside the model.

## Why it works

The earlier long-path argument placed its internal vertices in a consecutive interval after B. Now take any C−1 distinct spare ranks below T. The path can pass through them in any order. Even an internal vertex ranked zero cannot win, since every route to it goes through the same visible source. If it is common, the source is strictly cheaper.

For sufficiency, every prefix of a visible-origin walk ends below T. Edges incident to a rank at or above T therefore disappear without changing the exposed rows. This leaves at most T−N hidden ranks, so the earlier construction works at capacity C.

## Safe evaluation of the modeled packet

Use `ForkSlots.accept` for a bounded exposed graph. It filters the original edge list before appending the packet. Even one old edge at an unrelated source can otherwise alias a fresh rank and change the answer.

```lean
import SlotRun
open Envelope
#check ForkSlots.exactPrice
#eval ForkSlots.price [1,4,7] 3 30 8
#eval ForkSlots.fill [1,4,7] 3 30 8
#eval ForkSlots.accept [2,3,4] 5 1 2 [(2,1),(3,1),(4,1),(20,2)]
#eval ForkLadder.accept [(2,1),(3,1),(4,1),(20,2)] (ForkSlots.packet [2,3,4] 5 1 2)
```

The first two values are 8 and [0,2,5,6]. The filtered result is true. The unfiltered one is false because the emitted tip at 20 gains a direct link to the port it was meant to omit. This does not contradict the earlier packet theorem, which required all old sources below T.

`check` needs a DAG with the stated hidden destination cover and a bound on exposed walks. `wide` drops the cover requirement altogether at saturation. Both require the exposed bound. The evaluator does not validate that bound for the caller. The exact price concerns the number of input occurrences. It leaves the number of differently labeled inputs as a separate objective.

```sh
python3.13 -B research/lean/library.py check Envelope.ForkSlots.wide
python3.13 -B research/lean/forkslots_controls.py
```

The disposable Vepo fixture supplies old edges and rank order. Injected collisions, chosen ranks, and observations are simulated.
