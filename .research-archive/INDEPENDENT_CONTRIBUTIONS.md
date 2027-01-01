# Independent contributions and exact verification

Start with a specific question about an exact revision. The equivalence relation that preserves an answer depends on the question.

| Question | Executable evidence | Boundary |
|---|---|---|
| Do proposals share writes or verification work? | [Contribution graph](independence/REPORT.md) | Six retained roles have disjoint writes. Three of 15 pairs select common Rust tests. Inference and historical acceptance are unavailable. |
| May a merge be regrouped? | [Composition laws](delta-algebra/REPORT.md) | Even clean merges depend on history and grouping. Preserve the ordered original inputs for repair. |
| Can a parse be forecast from isolated contributions? | [Projection forecast](productivity/projections/REPORT.md) | The forecast matched 64 combinations. The initial clean-syntax prediction failed. A crossing edit can create a diagnostic. |
| Can a small number of checks classify many choices? | [Repository space](repository-space/REPORT.md) | Only the closed fixture justifies the factor scopes. With an omitted dependency, some true failures were predicted to pass. |

## Replay

Use Python 3.11 or later, Git, and Vepo. The algebra and repository-space pilots create disposable repositories. The contribution graph can be reconstructed from the archived capture alone. The projections and original stream workload need the retained Delta store. Keep generated files outside a managed Slot.

```sh
scratch=$(mktemp -d)
python3 -B research/independence/measure.py analyze research/independence/capture.json \
  --summary "$scratch/summary.json" --graph "$scratch/graph.json"
python3 -B research/delta-algebra/check_laws.py --vepo "$(command -v vepo)"
python3 -B research/repository-space/pilot.py --vepo "$(command -v vepo)" \
  --output "$scratch/oracle"
```

For differential validation, run `python3 -B research/productivity/oracle.py /path/to/control /path/to/candidate`. Both builds see the same immutable IDs and draft mutations in a private fixture. This tests observable behavior, including errors and recovery, across 35 requests.

The stream and the archived projection evidence were recorded at `d6036f20`, where one unreadable path made its whole input unavailable. Later builds report such an input per path, with a `files` array that keeps its readable siblings. The oracle accepts either shape and still passes all 35 requests. It checks the failed paths of a partly unavailable input against the summary error, not the diagnostics of the siblings. `productivity/projections/replay.py` also accepts either shape, but `evidence.json` was not regenerated. Its fixed eleven-path control and error strings describe the older whole-input behavior.

## Engineering implication

A safe place to share work in syntax checking is inside one authenticated input. A cached result for a previous input cannot establish the next input's availability. Each input needs its own Delta, draft token, repository, namespace, mode and path checks. Once the pinned root has been authenticated, several leaf reads can reuse it and their common directory prefixes. Reauthenticate file contents, isolate submodule discovery and discard retained trees at the end of that input.

Narrow scopes can help choose a candidate even when they cannot certify it. Always check the exact selected revision. A verifier change can make an input relevant without changing any previously sampled answer.
