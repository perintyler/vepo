# Validation plan

Use a constructed wire-format migration with two independently deployed readers and a writer. Check an exact snapshot after each step against its active contracts, including a tightened requirement. Look for a sequence with current passing evidence for every prefix. Independently enumerate every complete rollout and replay its behavior. Try stale greens, missing observations, a final-only green rollout and a fully refuted choice set. Preserve commands, results and counterexamples. No real builds or timing.

## Outcome

Ran `python3 -B observe.py` and `python3 -B verify.py > run.txt` from the trial directory (using absolute script paths). All 43 toy observations matched the separate compatibility specification. Exhaustive enumeration confirmed eight scenarios. In particular, a current final green with strict readers was unreachable. Four failed snapshots covered all 12 strict-reader orders. Allowing both bridges gave 2 ready orders out of 48.

Withheld a final check while retaining an older green, removed an intermediate check, injected a contradictory rerun and tried no records. Each produced untested. The omitted and contradictory data are constructed in verify.py and kept separate from observed outcomes. See run.txt and results.json for the inferred decisions. No timing or real releases.
