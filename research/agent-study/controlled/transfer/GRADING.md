# Transfer panel audit notes

The workflow, price model and panel order were fixed in PROTOCOL.md before reading task specs. Panel arms use byte-identical run.py, trial.py and focused/{panel,retrieve}.py from the earlier study. sources.sha pins public materials. Private case authors worked concurrently with the solvers and had no access to solver outcomes as part of their tasks. They calibrated workloads against untouched and independently fixed controls. The optimizer target is 1.20× geometric mean improvement with behavior preserved. This is a small task-panel experiment. The author-selected workloads can favor the reference approaches.

## Grader correction

The first p2 grade accepted A and rejected G, V and M. Investigating the assertions showed the record fixture returned modifications only for the exact command `jj status`. The compact submissions used `jj diff --summary`. On clean and CRLF-modified disposable repositories with jj 0.48.0, the latter showed the same tracked modifications, including paths with spaces and non-ASCII characters. See [jj_control.py](jj_control.py) and [output](jj-extended.txt).

The case author independently broadened the allowed message flag, order of explicit filenames and wording of the changed note. The coordinator changed the mocked output and inspection assertion to accept either observed command. All four saved submissions, pristine and gold were regraded against the same corrected fixture. All submissions and gold passed, pristine failed. The original machine scores are retained under p2-initial/. The author-final.py file there records the version immediately before the command correction. The main comparison uses the corrected grade and reports sensitivity to original grades. These are simulated benchmark command plans with an extra real JJ format check.

## Other outcomes

The i3 public check only examines outputs and basic streaming. The held-out check also compares exactly which items have been pulled from source generators after a partial read. Changing that sequence changes observable side effects and the state of the inputs. Preserve this strict requirement in every arm. A faster implementation with different consumption earns no credit. See [diagnostic reruns](failure_details.txt). The p1 script has no top-level functions or classes for the retriever, so the compact arms had an empty source excerpt. The p2 excerpt lacked the jj_lane definition. These are real limitations of this retrieval policy. All scripts were frozen for the panel.

See [diagnosis review](DIAGNOSIS.md), [source checks](provenance.json), [candidate-level results](trials.csv) and [aggregates](summary.json). Grade scores are conditional on these tests, with no whole-project pass implied. Timeouts and unavailable service responses count as failed attempts. A missing usage record prevents a whole-arm dollar estimate.

## Record path syntax check during replication

The second panel exposed another false rejection in the compact Git control. It selected exact paths with JJ's file: prefix. Tested the three observed forms against JJ 0.48.0 in separate temporary repositories with real commits, two intended edits and two unrelated CRLF changes. Plain paths, file: and quoted root-file: committed the same intended edits and left both unrelated files in the working copy. [Script](../jj_paths.py) and [raw result](../jj_paths.txt).

The final fixture accepts only these verified argument lists. Both panels retain their prior grades and grader version in p2-before-filesets/. All eight submissions and both sets of positive and negative controls went through the identical revised grader. The newly accepted Git control does not change the primary V/A comparison. The second memory-assisted attempt still fails because it edits the caller's notes in place. Scores using the narrower command matcher are a sensitivity check only.
