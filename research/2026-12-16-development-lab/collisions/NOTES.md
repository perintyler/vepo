# Trial log

1. Proposed before executing any case. Use constructed queue submissions with a lost acknowledgement and a retry of the same logical job. Change sender backoff and receiver deduplication retention in separate files. Predict using isolated observations only. Freeze the inputs, the rule and all predictions with a digest sent to the parent before running a combined case.
2. Validate with an independent tick-by-tick receiver simulator and a count of accepted jobs. Require the base and each edit in isolation to pass. Compare a boundary crossing to a one-tick near miss. Try to defeat the prediction with a delivery delay outside its declared envelope. No real jobs or builds.

3. Wrote the fixture, predictor and replay harness. Generated forecast.json by running only predict.py. Sent digest 568203b4f63b915533ad064c1fee14af615201c04281c4e06f6846a311bb0d53 to the parent before executing check.py. Expected a duplicate at 20 ticks under (1, 1) jitter and no duplicate for the 19-tick variant. Deliberately constructed examples, no held-out repository evidence.
4. Ran check.py against the frozen digest. All isolated checks passed. Both combined predictions matched. The extra tick broke the near miss only in combination. See replay.txt.
5. Added remedy.py after replay. Retentions of 20 and 21 both failed somewhere in the expanded cases. 22 passed all. See remedy.txt.
