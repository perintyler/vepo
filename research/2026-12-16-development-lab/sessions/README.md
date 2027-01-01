# Same edit, two explanations

**Resume by restoring `pdf.embed_fonts=true` in `reports.ini`.** In the constructed A run, worker A disabled embedding for the email size limit ([report/7](trial.py#L11)). A printer test kept the same setting ([report/8](trial.py#L12)). The user then required embedded fonts for offline readers ([report/9](trial.py#L13)). A's delayed write landed after that reversal.

## What the replay establishes

Two workers received different assignments to make exactly the same edit. Swap which worker writes first and stop there. The transcript, assignments and file hashes are identical in both runs. The last request matching the key and value points to report/8 both times. That explains B's print test and misattributes A's edit. Reading the current request alone is enough to fix the file in both runs.

For the explanation, retain a receipt at write time with the job ID, path and before/after hashes. Follow the job to its assigned turn. Separately, follow explicit replacements backward from the current instruction to the assigned turn. Only those turns appear in the answer. A missing link in the replacement history preserves the original explanation and withholds the recommendation. Removing private reasons leaves IDs and the structured setting intact, so the action survives and both reasons become unknown.

**Counterexample.** Mislabel A's write as B's and the entire input equals the valid B run. Hashes cannot establish who wrote the change. This assumes trustworthy assignment and write records, an up-to-date current instruction, a single revision chain and permission to retain structured decisions. The prototype handles one exact transition. It cannot recover intent from an unrecorded session or verify deletion from other stores.

## Reproduce

Run from this directory with Python 3.9+ and the standard library.

```sh
python3 trial.py | diff -u evidence.txt -
```

[Python prototype and synthetic inputs](trial.py) · [Recorded output](evidence.txt) · [Trial log](NOTES.md)
