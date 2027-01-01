# Which comparison changes the review?

**Run the cache repair alone if deciding whether to advance it separately. Run the unchanged parent if deciding whether validation caused the observed failure.** The same evidence supports both questions.

In the [archived Packaging replay](../../2026-12-16-behavior-pilot/out_field/hash.json), validation A raised `AttributeError` on both published hash tests. A plus the cache repair B passed both. Either A introduced a regression that B masked, or the failure already occurred on the parent. Separately, the combined pass might require A or B might pass alone.

| Decision | Next comparison and archived result | Recommended action | Checks until decided, chosen / parent first / B first |
|---|---|---|---|
| Attribute the failure | Parent raised `AttributeError` on both | Track as pre-existing | 1 / 1 / 2 |
| Split the repair | B passed both alone | Advance B alone to wider testing | 1 / 2 / 1 |

The parent comes first in the [Git attempt 1 archive](../../2026-12-16-behavior-pilot/out_field/hash.jsonl) after masking the two missing views. Counts are inferred by replaying each question separately. Asking both costs two comparisons in either order. A reviewer who already knows which control to run can match this with a checklist.

## Reproduce

From the lab directory using Python 3 and the sibling behavior pilot archive, run

```sh
python3 -B nextcheck/nextcheck.py
python3 -B nextcheck/nextcheck.py --reveal
python3 -B nextcheck/test_nextcheck.py -v
```

The first command plans without reading the archive. The second checks the pinned log, input transcript, shared parent, payload and tree digests, then replays [these results](evidence.txt). No builds occur. I had already read the pilot summary. This retrospective exercise models a review decision. It records no actual maintainer action.

## Limits and counterexample

The operator supplies the decision rules. The tool enumerates four possible completions of the two missing views. It recommends a view only when each supported outcome leaves one action. Mixed results, a wrong tree or an unexpected exception stop the replay. Matching exception types on these probes cannot establish identical root causes or rule out unrelated regressions.

**Constructed counterexample.** Suppose B passes alone, as observed, but the parent passes too. A would now be a regression despite the two green candidates. Neither check alone guarantees an answer to the stronger question of whether B repaired a failure on the parent. The tool abstains for that question. In the actual replay both observations were needed.
