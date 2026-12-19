# Find changes that work together

Use `vepo experiment` with a fixed check and one to 32 distinct, resolved
Deltas on the same Git base. Vepo resolves names in one snapshot, pins the
revisions and checks subsets in private directories. It uses queue composition
(including fork ancestry) and the private diagnostic settings and logs used
by compare and counterfactual verification. It never lands anything.

## Try the planner race

Two real implementations of the subset planner in this PR passed the same
coverage check. Which one should a reviewer choose when the budget runs out?

```sh
cargo build -p vepo-cli
bin="$(cargo metadata --no-deps --format-version 1 | python3 -c 'import json,sys; print(json.load(sys.stdin)["target_directory"])')/debug/vepo"
repo="$(mktemp -d)/race"
python3 scripts/demo-experiment.py --vepo "$bin" "$repo"
```

The demo creates a new Git repo and preserves the cases, two JSON reports
and local logs there. The baseline misses subsets. A and B each repair it.
Applying both to the same file conflicts, so that row stays inconclusive.
The probe tries budgets 2 through 5 with three changes. The first difference
occurs at budget 4. A checks masks `[0, 7, 1, 2]` and B checks `[0, 7, 1, 6]`.
We picked A to cover more individual candidates before testing removals.
The demo copies A's exact output into `regression.json` and checks it against
both original IDs. A passes and B fails.

## Run an experiment

```sh
vepo experiment parser behavior docs --budget 8 --jobs 2 -- sh check.sh > report.json
```

Supply a trusted, deterministic check that exits **0** on success, **1** only
when the assertion fails and another code for setup errors, missing tests or
other unknowns. Keep the check fixed across candidates. Wrap runners with
different conventions such as Cargo (often 101 on failure). This measures
command outcomes. It cannot tell whether a changed test stopped running or
whether two failures have the same cause. Use `verify --mode counterfactual`
when you need named test evidence.

The command prints JSON and exits zero on a completed exploration, including
failed and inconclusive checks. Invalid requests or coordinator errors fail
the command. Read the report as follows.

- `inputs` maps each name to a full immutable ID and a single bit. For the
  example, parser is 1, behavior is 2, docs is 4. Mask 0 denotes the base,
  3 means parser plus behavior, and 7 includes all three.
- `rows` records each attempted mask, its candidate ID when available and
  the check evidence. A dependency from passing 7 to failing 6 means
  removing parser caused a failure **in that combination**.
- `repairs` lists passing supersets of each failure, omitting those with
  smaller observed passing additions. A repair from 0 to 3 adds both parser
  and behavior. `minimal: true` means every proper subset of that addition
  was observed to fail. Missing or inconclusive intermediates give `null`.
  No monotonicity or unique fix is assumed.
- `--budget` limits attempted subsets to 2–256 (default 64), starting with
  base, full set, singletons and one-at-a-time removals, then smaller subsets
  first. Conflicts consume a slot. `untested_subsets` counts omitted masks.
  `--jobs` controls concurrent private checkouts (1–8, default 2).

## Promote an observation to a regression

Provide a JSON array of unique inputs. Each probe receives one string as
a single argument. The probe must exit zero and print the observation.
Vepo compares exact UTF-8 stdout, including the final newline. Successful
probe output is data even when it contains text such as `SyntaxError:`. Nonzero
probe exits, more than 4096 bytes or U+FFFD give inconclusive results.

```sh
printf '%s\n' '[{"input":"3,3"},{"input":"3,4"}]' > cases.json
vepo experiment A B --probe ./probe.sh --cases cases.json -- ./probe.sh > report.json
jq '.disagreements' report.json
```

After reviewing the output, save the preferred regression object in an array.
For example, to select A's behavior on the planner input above and replay
it in the demo repo, run the following in Bash with jq installed.

```bash
cd "$repo"
jq -e '[.disagreements[] | select(.input == "3,4") | .observations[] |
        select(.mask == 1) | .regression] | select(length == 1)' search-report.json > preferred.json
ids=($(jq -r '.inputs[].id' search-report.json))
"$bin" experiment "${ids[@]}" --probe ./probe.sh --cases preferred.json -- ./probe.sh > replay.json
jq '.probes[] | {mask, input, expected, stdout, outcome, log_id}' replay.json
```

Commit the reviewed cases with the probe in your project. Cases accept
1–32 entries in a file up to 256 KiB. Each entry has `input` (up to 4096
bytes without NUL) and optionally `expected` (the exact stdout string).
Every case runs against **every singleton**, even if its common check failed.
Budget for up to 32 × 32 additional executions. Vepo rejects a subset budget
too small to check all those singletons. Only candidates passing the common
check contribute to `disagreements`. An empty list establishes no equivalence.
Use `probes` to distinguish matches, mismatches and missing observations.

## Evidence and limits

Join a conclusion to the rows by mask and to probes by mask and input.
Use `vepo logs LOG_ID --stream stdout --json` for the recorded output.
Replay with the original ordered IDs, command, budget, probe and cases.
Keep the inputs reachable (for example with `vepo fork ID saved-name`)
before garbage collection. Pins last through execution. Logs and IDs are
local to the store. Preserve source, config, tools and reports for others.

Conflicts, unavailable logs, detected setup errors, changed projected inputs
and contradictory observations on identical projections stay inconclusive.
The report separates the full projected `input_digest` from `auxiliary_digest`,
which fingerprints files installed by `sync_files`, generated `.env` content,
port overrides and service bindings. When these auxiliary inputs differ across
otherwise usable checks, Vepo withholds dependency and repair conclusions.
It applies the same rule to probe observations and checks each probe against
its own candidate's check. For example, a `{{slot}}` template can change
between workers. Prefer a fixed fixture for comparisons. Using `--jobs 1`
can reduce slot variation but does not guarantee the same slot.

There are no automatic retries. A single run can miss flakiness. The input
digest covers the projected manifest. External executables, dependencies,
services, timing and process environment can still vary. Checks and probes
must ignore runtime metadata such as `VEPO_SLOT`, `VEPO_DELTA_ID`, private
directory names and worker-specific ports. Run trusted code
with appropriate time and output limits. The budget bounds attempts, not
elapsed time or log size. Reports and logs may include sensitive output.

See [measurements and parallel development notes](EXPERIMENT_BENCH.md).

## Isolate an interaction and screen alternative repairs

Suppose A and B each pass, but together they fail. A failing pair has no
passing superset in a two-change experiment, so the ordinary dependency
and repair lists may both be empty. Use the experimental search mode to
answer a different question. Which failing sets have only passing strict
subsets?

```sh
vepo experiment A B --search --repair fix1 --repair fix2 --jobs 2 -- sh check.sh
python3 scripts/experiment-search-demo.py --vepo target/debug/vepo
```

Each repair is a separate, complete alternative Delta on the same base.
Create them yourself or have agents fork the composed change and edit each
fork. Include preservation tests in the check so simply deleting the
feature cannot win. The demo builds disposable fixtures, checks the
minimal sets against full enumeration, and exercises reuse and selection.

* Search accepts up to 16 input changes. It requires a passing base, then
  prioritizes the full set and smaller subsets in bounded batches.
  Mask 0 denotes the base. Mask 3 selects the first two changes.
* A known failing subset rules out its strict supersets as **minimal**
  failures. Their actual outcomes remain unknown. A later change can
  mask a failure. An inconclusive check or conflict never proves a pass.
* Read `diagnosis.minimal_failures` with `diagnosis.complete`,
  `unresolved_count` and `pruned_count`. Each certificate needs a
  failing observation and passing observations for every strict subset.
  An inconclusive mask still counts as pruned if a strict subset fails.
  A budget can expire before all minimal failures are known.
* When the base passes and the complete set fails, up to 32 alternatives
  run with the same worker limit. Each passing alternative must pass again
  in a fresh private checkout with matching input digests. These checks
  are additional to the subset budget. `race.recommended_id` selects
  the first verified alternative in the supplied preference order, or
  null. If a repair check contradicts the passing base or failing full set
  on identical inputs, the report withholds a recommendation. A selected
  repair establishes repeatability for the supplied command only.
  For named-test evidence use `vepo review` with the chosen ID.
* The original fixed plan remains the default. Differential probes are
  available on that path. Search, exact masks and resumption use checks
  only.

### Resume a trusted local experiment

```sh
vepo experiment A B --masks 0,3 --context "$CONTEXT" -- sh check.sh > first.json
vepo experiment A B --search --context "$CONTEXT" --resume first.json -- sh check.sh > next.json
```

Set CONTEXT to a nonempty fingerprint of external inputs you control,
including dependencies, toolchains, interpreter scripts outside the tree
and mutable state. Only use this with deterministic checks. Omit resume
and rerun when uncertain. Save JSON outside the source tree. Keep the
local Vepo logs. Older reports without a resume key cannot seed a search.

The budget counts distinct observations including reused rows. Explicit
masks request exactly those subsets. Search can continue from a partial
report. The `planner` object counts rounds and executed and reused subset
checks. Repair screens and replays always run afresh. Each conclusive
row is checksummed with its logs and the run identity. The identity
includes the ordered Delta names and revisions, repository, base,
command, build, configuration, environment, absolute executable candidates
and context. It may invalidate after harmless environment changes.
Mutable setup commands, synchronized files, services and slot-dependent
`[env]` templates are unsupported for reuse. Missing logs or changed identity cause an error. Use only
reports you trust. Checksums detect accidental changes and do not
authenticate the writer.
