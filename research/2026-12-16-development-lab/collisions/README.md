# Two clean edits can enqueue one job twice

**Keep the deduplication record for at least 22 ticks** if both proposed backoffs and up to one tick of extra final delivery delay are allowed in this constructed queue. The last retry can arrive at tick 21. Expiry runs before admissions in the same tick.

## Prediction and observation

The sender uses the same job ID after losing two acknowledgements. Each retry gap independently grows by zero or one tick. A receiver remembers the first admission for 60 ticks, without renewing on a duplicate. Agent A changes only `receiver.json` to retain records for 20 ticks. Agent B changes only `sender.json` from gaps of 2 and 4 ticks to one of the options below. The fixture overlays these JSON files and rejects path overlap.

| Agent B gaps | Latest send | Frozen prediction with A | Observed with A |
| --- | ---: | --- | --- |
| 5, 13 | 20 | Duplicate | Admissions at 0 and 20 for jitter (1, 1) |
| 5, 12 | 19 | Unique | One admission for every jitter choice |

The base and each edit alone admitted exactly once on all four jitter choices. File overlap flags neither pair. Warning whenever both settings change flags both. For these settings a simple comparison of maximum retry age against retention is enough. The prototype obtains the boundary from isolated two-arrival probes and the schedule from isolated sends. A separate replay counts actual admissions tick by tick.

**Suggested workflow.** When both agents touch this known queue contract on the same base, compare their isolated observations in the background. Replay only a predicted crossing. Attach one warning per confirmed pair to the merge preview with the failing arrivals, admissions and smallest safe retention for the declared bounds. Suppress repeats and keep near misses quiet. If delivery bounds are unknown, show coverage as unknown in the preview. This policy is a proposal. The experiment measures no real-world alert rate.

**Counterexample.** The forecast assumes instant delivery. Delay just the last delivery by one tick and the near miss also admits twice, even though each edit alone still passes. A 21-tick retention fixes the original failure but fails under this delay. The follow-up in `remedy.txt` shows 22 works across both schedules and both delays. These results depend on fixed expiry from first admission, a stable key and a finite retry schedule. The cases were designed to exercise the boundary. They do not establish automatic discovery of contracts in arbitrary code.

## Reproduce

From this directory with Python 3.8+ and a shell supporting process substitution, each comparison should print nothing.

```sh
diff -u forecast.json <(python3 -B predict.py)
diff -u replay.txt <(python3 -B check.py 568203b4f63b915533ad064c1fee14af615201c04281c4e06f6846a311bb0d53)
diff -u remedy.txt <(python3 -B remedy.py)
```

The digest was sent to the parent before joint replay. It covers the forecast and, through its input hashes, the original scripts and settings. The extra remedy sweep was written afterwards.
