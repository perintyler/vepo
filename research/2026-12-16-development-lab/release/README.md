# A green final invoice release can be unreachable

**Deploy settlement with the bridge reader, then receipts with the bridge reader, then the clean writer.** The two readers may swap places. These are the only two fully evidenced orders among 48 combinations of choices and orders in this constructed trial.

## Reproduce

From this directory with Python 3.9+ and the standard library, run

```sh
python3 -B observe.py
python3 -B verify.py
```

The first script executes toy invoice checks and replaces [observations.jsonl](observations.jsonl). The second independently checks every observation against a format compatibility table, tries every option tuple and deployment permutation, checks the planner's answers and replaces [results.json](results.json). See [run.txt](run.txt) for captured output. No project code was built or deployed.

## Why a green check can mislead

Snapshots list writer, settlement and receipts in that order. Old services use `total_cents`. A dual writer sends both keys. A clean writer sends only `minor_units`. A strict reader requires the new key and a bridge reader accepts either. At baseline and after each change both readers must return the amount (delivery/1). At completion wire/1 required the new key. Its replacement wire/2 also bans the old one.

* Checking each upgrade alone catches immediate breakage. A dual writer and each bridge reader pass delivery separately. Together they still emit the banned key.
* Testing the exact final snapshot catches that violation. But clean/strict/strict passes both current checks together. Deploying clean first breaks both old readers. Either strict reader first breaks on old events. No first move works.

| Evidence and choices | Decision |
|---|---|
| Strict readers, wire/1 | Dual first, then readers in either order |
| Same choices, wire/2 result withheld at dual/strict/strict | Untested. Run wire/2 on that snapshot. Both remaining orders need it. |
| Restore that failing result | Impossible. Three failing first moves and the dual final failure cover all 12 orders. |
| Allow bridge readers | Use the order above. |
| Withhold delivery/1 at old/bridge/bridge | Untested. Check that intermediate snapshot even though the final is green. |

[plan.py](plan.py) uses recorded results keyed by the full snapshot and check revision. It searches one deployment at a time, caching equivalent snapshots. A failure blocks the branch. Missing or conflicting results count as gaps. It returns a path with the fewest gaps, or failed snapshots covering every path. Only zero gaps warrants release.

This conclusion assumes deterministic, immutable variants, one change per service, and history-independent snapshots. A temporary dual deployment followed by a clean writer would expand the choices. Queued events, overlapping instances and persistent effects are outside the fixture. The three sample amounts establish no production guarantee.
