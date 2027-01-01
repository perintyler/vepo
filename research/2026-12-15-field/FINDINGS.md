# Can a graph reduce the cost of locating real regressions?

**Decision** Keep selection advisory. Across three independent 16-commit histories, compressing identical source trees saved three of 24 executions per round against ordinary Git bisect. Limiting Git to the source directory matched that result. Restricting Git to files imported at either endpoint saved one more call. The observed savings came from knowing which files the test could use. These results give no reason to skip verification automatically.

Every strategy found the same first failure on all three repetitions. Afterward we replayed the remaining 15 first-parent changes to `src/` in order, excluding the identified change. All 36 reconstructed candidates passed the regression test twice. This says only that the focused symptom disappeared. We have no full-suite verdict on those trees and did not land them. Several commits changed only files outside the measured source directory.

## Real upstream cases

| Project | Upstream regression | Failure reproduced with the upstream fix's test |
|---|---|---|
| [Click](https://github.com/pallets/click/commit/262bdf02288daf9a37b9e815b44acafd62b5c6fe) | CliRunner started raising at end of input | [Three pipeline cases](https://github.com/pallets/click/commit/93c6966eb3a575c2b600434d1cc9f4b3aee505ac) |
| [Packaging](https://github.com/pypa/packaging/commit/1676a10cdad3f6183dc7f738d3a30950c67199a4) | Copying a Version left the hash cache unset | [Two trimmed release hash cases](https://github.com/pypa/packaging/commit/a33b2941bf334823ab48b059611158d37da5846e) |
| [attrs](https://github.com/python-attrs/attrs/commit/89a890a3262273514619d1881c6a8b0fe26c66ac) | State format change broke old pickles | [Frozen and mutable unpickle cases](https://github.com/python-attrs/attrs/commit/c9150d278ced32056d73c239ff64034e5056bcb6) |

We selected known upstream regressions with a reproducible failure and an accessible test. Each window ends before the fix and spans 17 first-parent snapshots. An independent audit ran the focused test on every snapshot and the eventual fix. All three windows had exactly one pass-to-fail transition. Search received the endpoints without intermediate audit labels. The audit includes the known trigger's parent and the trigger. We checked every returned boundary against the audit.

## Cost per trial

The executions column includes confirming both endpoints, all intermediate checks, then independently testing the reported culprit and its parent. The last column adds two fresh tests on the reconstructed candidate. Counts were identical in all three repetitions. Timing covers localization through the parent and culprit check. The reconstruction ran separately. Timing includes a local shared clone for each Git bisect run, and excludes the common setup, historical audit and later omission study. The three projects ran concurrently on a busy Mac with Git 2.53.0 and Python 3.11.15. Treat times as a diagnostic only.

| Project | Strategy | Executions | Median seconds (range) | Including omission checks |
|---|---|---:|---:|---:|
| click | git | 8 | 5.42 (4.59–7.82) | 10 |
| click | git-src | 7 | 5.70 (3.60–8.65) | 9 |
| click | graph | 7 | 4.90 (3.65–6.17) | 9 |
| click | git-imports | 6 | 5.12 (3.76–6.01) | 8 |
| packaging | git | 8 | 4.55 (4.06–8.02) | 10 |
| packaging | git-src | 8 | 6.50 (4.55–8.50) | 10 |
| packaging | graph | 8 | 5.23 (4.39–6.17) | 10 |
| packaging | git-imports | 8 | 6.03 (4.50–8.98) | 10 |
| attrs | git | 8 | 5.36 (4.98–8.26) | 10 |
| attrs | git-src | 6 | 5.97 (3.88–7.30) | 8 |
| attrs | graph | 6 | 4.97 (4.10–5.56) | 8 |
| attrs | git-imports | 6 | 5.08 (3.93–8.76) | 8 |

The four methods are ordinary first-parent `git bisect run`, Git restricted to `src/`, binary search on transitions between distinct adjacent `src/` Git tree IDs, and Git restricted to the union of observed project imports at the endpoints. The graph method uses Git objects directly. This is an algorithm experiment. No Vepo queue or rescue command is timed here. The imported-path heuristic can miss conditional imports, configuration, missing files or data reads. Endpoint imports are a weak proxy for actual dependencies.

Across three repetitions there were 258 localization calls, 72 omission checks and 54 audit calls. The harness also did a separate 15-call fixture preflight. All methods use the same upstream regression tests, fresh extracted sources, import-origin assertions, fixed test counts and fresh subprocesses. Packaging uses the relevant functions extracted from the upstream test module. The attrs adapter supplies the two fixture parameters. Each test is run against source from the specified historical revision.

The [earlier batch study](../2026-12-15-graph/FINDINGS.md) grouped split renames and used a prior failure of an identical patch. These histories test a different question, locating a first regression and checking its removal. They do not establish whether online learning helps on repeated patches or whether a batch with multiple interacting failures can be rescued more cheaply.

## Reproduce

Copy the scripts and requirements into a fresh working directory. Git clones are disposable. Only run the historical tests in an environment where the upstream project code is trusted.

```sh
uv venv --python 3.11 .venv
uv pip install --python .venv/bin/python -r requirements.txt
mkdir upstream ledgers
git clone --bare https://github.com/pallets/click.git upstream/click
git clone --bare https://github.com/pypa/packaging.git upstream/packaging
git clone --bare https://github.com/python-attrs/attrs.git upstream/attrs
.venv/bin/python -B history.py preflight upstream
for repo in click attrs packaging
do
  .venv/bin/python -B history.py "$repo" upstream ledgers
done
.venv/bin/python -B omit.py upstream ledgers
.venv/bin/python -B audit.py
```

[Raw runs](ledgers/) · [Search](history.py) · [Source reconstruction](omit.py) · [Independent ledger checks](audit.py) · [Pinned dependencies](requirements.txt)

