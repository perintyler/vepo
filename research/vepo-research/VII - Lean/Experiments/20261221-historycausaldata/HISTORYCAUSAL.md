# Cache replay with a prefix-only policy

```lean
import CausalPanel
open Cache Cache.Causal Envelope
#check Cache.Causal.law
#check Cache.Causal.allLaw
#check Cache.Causal.separation
#check Cache.Causal.valid
#check HistoryCausal.law
```

Start with the cold cache and optional bypass model of HISTORYRESIDENCE.md. The source may choose any feasible plan per trace. The destination chooses one resident set per **encoded prefix** across all those traces. It sees the key of each successful acquisition, the errors and the hit flags. Its decision cannot depend on future events, the preimage of an encoded success, or the source resident set.

Call a key eligible if some preimage fits the source by itself. For a horizon of n events, one policy works exactly when **every set of fewer than n eligible keys fits the destination**. A single rule can operate for unbounded horizons exactly when all finite eligible sets fit.

* Given a set of m < n keys, acquire one individually fitting representative of each with the flags off. Each key could be the next required hit under a suitable source plan. The policy must hold them all at this common prefix.
* Conversely keep all eligible keys seen so far. Evict everything at the last event. Every source hit has an earlier acquisition and a singleton-fitting preimage. One unbounded policy can omit the final eviction if all finite eligible sets fit.

For a one-slot source and destination with identity encoding, trace-specific replay always works. The prefix policy already fails at length three on two distinct keys. See CausalAll.lean. For the shared tagged histories from HISTORYFRONTIERTAGS.md, add the same active-test coverage requirement for reference recognition.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryCausal.law
python3.13 -B research/lean/historycausal_controls.py
```

The Lean policy is noncomputable in the abstract model. Finite games independently evaluate feasibility including ambiguous preimages. The ranked fixture supplies parents and IDs. Capacities, acquisition streams and variants are simulated.
