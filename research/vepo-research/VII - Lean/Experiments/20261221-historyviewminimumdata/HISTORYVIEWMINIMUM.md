# Find a shortest adequate input catalog

```lean
import ViewMinimumScan
open Cache Cache.ViewMinimum
#check ViewMinimum.exchange
#check ViewMinimum.minimum
#check ViewMinimum.overhead
#check ViewMinimum.global
def sourceKey (x : Nat) := if x<2 then 0 else 1
#eval shortest [0,2,3] (· == 0) sourceKey id
#eval shortest [0,1,2,3] (· == 0) sourceKey id
```

Fix a key change and permitted hits. Start from a trusted reference in the sense of HISTORYVIEWPROBES.md. A shortest adequate catalog always has between r and r + 2 inputs, where r counts distinct source keys with at least one permitted input.

Choose any one permitted representative per such source key. For every adequate competitor there is an equally short or shorter catalog that starts with these representatives and appends at most two inputs of the competitor. A split or merge may already be visible, may use one representative with one extra acquisition, or may require two extra acquisitions. This is why the choice of initial representatives does not have to be optimized.

The selector checks the empty addition, singletons and ordered pairs. For a reference of length n this gives 1 + n + n² candidates, including repeats. This counts candidates only. Output membership is by input value. Order and multiplicity need not be preserved.

In the examples only 0 can be hit. Both references see a split, so both suffice. In the first, the split needs 2 and 3, making three rows necessary. In the second, input 1 witnesses a split together with 0 and two rows suffice. A trusted partial catalog gives minimality among lists drawn from it. Complete coverage gives global minimality. The selector minimizes row count, with no assumption about a native Vepo cache. Disposable rank tests only order the modeled graphs.

```sh
python3.13 -B research/lean/library.py check Cache.ViewMinimum.global
python3.13 -B research/lean/historyviewminimum_controls.py
```
