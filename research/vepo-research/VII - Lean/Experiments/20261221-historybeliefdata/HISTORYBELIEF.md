# Which keys must remain resident?

```lean
import BeliefPanel
open Cache Envelope
#check Belief.mandatory
#check Belief.law
#check Belief.window
#check Belief.contrast
#check HistoryPreview.law
```

Fix any collection of finite traces, each feasible from a cold source cache. The collection may omit prefixes or be empty. The policy sees the whole encoded prefix and up to d following encoded events with flags and errors. This view is taken when choosing what to retain. Required hits use the state from before their acquisition.

For each view, look at every permitted continuation with exactly that encoded past and preview. Collect the keys whose first successful acquisition in **some** continuation requires a hit. The union must fit at every reachable view. That condition is also sufficient. Keep precisely the union.

A newly required key at a child view has a witnessing trace. That trace was possible at the parent too. Unless the intervening event acquired this key, the same trace already required it at the parent. Aliases are handled by applying the key map before finding the first success. Stopping adds no obligation.

## An error alphabet can change feasibility

Use identity encoding, two Boolean keys, one slot and zero weights. With a preview of one success, a required hit pins the sole key. An optional success refreshes its key, leaving only the other key potentially needed beforehand. This works at every horizon when errors are impossible. With an error symbol, horizon n works exactly when n ≤ d+2. Thus at n = 4 and d = 1 the answer changes.

For tagged histories, the positive-horizon theorem HistoryPreview.law combines this capacity check with coverage of the minimal matching-status failures from HISTORYFRONTIERTAGS.md. The abstract strategy is noncomputable. No bound for discovering all completions or production policy is claimed.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryPreview.law
python3.13 -B research/lean/historybelief_controls.py
```

Tests use exhaustive short games and modeled streams over keys derived from the ranked fixture.
