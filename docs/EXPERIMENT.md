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
