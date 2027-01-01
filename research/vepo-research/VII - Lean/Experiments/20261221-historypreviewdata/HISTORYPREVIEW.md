# Cache replay with a preview

```lean
import PreviewLaw
open Cache
#check Preview.law
#check Preview.sufficient
#check Preview.suffix
```

Use HISTORYRESIDENCE.md and HISTORYCAUSAL.md. At each cut the rule sees the encoded prefix and the next d encoded events, truncated to what remains. The preview includes acquisition errors and required-hit flags. The rule must work on all source-feasible traces of at most n events.

When an error symbol is available, exactly two capacity checks are needed.

1. Every fitting source set with at most ⌊n/2⌋ entries has a fitting image. Count each distinct key once.
2. Every set of fewer than n−d keys with individually fitting preimages fits the destination. Use truncated subtraction.

Every run gives a plan, so the first check follows by the two-pass argument. For the second, request each chosen key once via a fitting representative with the flags off. Place d identical errors with flags off before requiring one of the keys to hit. Every key is possible and the common preview gives no indication which one. They must all be resident.

The construction works even if errors are impossible. Before cut n−d, store every observed key with a fitting preimage. At later cuts the full remaining trace is visible. Store just the keys whose next successful occurrence requires a hit. A feasible destination plan must contain those keys there. The next step can only introduce the acquired item.

```sh
python3.13 -B research/lean/library.py check Cache.Preview.law
python3.13 -B research/lean/historypreview_controls.py
```

See HISTORYBELIEF.md for the exact error-free result. Finite games use synthesized event streams and weights. The Vepo fixture supplies IDs and parent records.
