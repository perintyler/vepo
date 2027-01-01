# Can I carry this queue check forward?

**Rerun the legacy enqueue check.** In two constructed queues with identical SQL, schema and visible jobs, SQLite assigned 255 in one and 256 in the other. Only 255 fit the client's unsigned byte. A deleted job had advanced the second queue's AUTOINCREMENT sequence. The earlier display result is still relevant history for both queues.

## What the comparison uses

Within this in-memory trial both checks require the same [source](queue.sql), [harness](trial.py), SQLite build identifier and persistent schema. Display also compares ordered job rows. Enqueue compares the maximum job ID, the jobs entry in sqlite_sequence and the connection's query_only setting. Each comparison precedes execution. A changed or missing required observation requests a rerun. A match permits citing the earlier result with its original context. The proof actually executed both checks in every case.

| Constructed change from baseline | Rerun indicated | Observed display | Observed enqueue |
|---|---|---|---|
| None | Reference run | Pass | 255 passes |
| Retire ID 255 instead of 254 | Enqueue | Pass | 256 fails |
| Add an unrelated audit record | Neither | Pass | 255 passes |
| Rename the visible job | Display | Fail | 255 passes |
| Open for queries only | Enqueue | Pass | Write error |
| Hide the advanced sequence from the comparison | Enqueue | Pass | 256 fails |

A source hash plus row comparison catches the rename but misses the deleted job. Adding the sequence still misses the read-only connection. Comparing all stored rows would flag irrelevant audit traffic. A few check-specific fields are sufficient for the stable cases here. A local script can do this without a graph.

## Where it breaks

In the extra **stale_capture** case, every compared field matched at capture. An intervening insert and delete left the visible jobs unchanged. Execution then assigned 256 and failed. Never mark the target green from this comparison. For a current verdict, run on the intended isolated state and bind the result to that state. The fields were chosen by hand for these fixtures. Other schemas, temporary triggers or connection settings could change the answer.

## Reproduce

Run from this trial directory with Python 3 and its standard SQLite module.

```sh
python3 -B trial.py
python3 -B trial.py | diff -u evidence.json -
```

The first command checks the expected actions and observed outcomes. The optional second command compares the captured [evidence](evidence.json) byte for byte. A different SQLite build or diagnostic may change the output. See [trial notes](NOTES.md).
