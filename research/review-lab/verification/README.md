# Verification experiments

[Results and recommendation](RESULTS.md) · [PR 67 plan](pr67.json)

## Offline tests

Run from research/review-lab with Python 3.14 and Git. These tests use synthetic worker responses, historical test transcript extracts and frozen evidence reports. No model, Docker daemon or local cache is needed. The private runs and source bundles are excluded.

```sh
python3 -B -m unittest -v
(cd verification && python3 -B -m unittest -v)
```

## Repeat the PR 67 experiment

The bundled plan refers to the original revisions of PR 67, before the follow-up classifier change. Use a clone containing both commit objects, a trusted macOS Vepo executable with the skeleton backend and Docker. Set SOURCE and TOOL to absolute paths. The historical coordinator digest in pr67.json identifies one local build. The commands below explicitly pin your own build in a temporary config. A changed tool or image is a new experiment. Image preparation fetches Cargo dependencies. The optional native reproduction also requires a populated local Cargo registry.

```sh
set -eu
cd verification
out="$(mktemp -d)"
sha="$(shasum -a 256 "$TOOL" | cut -d ' ' -f1)"
python3 -IB provision.py --source "$SOURCE"
python3 - "$out/config.json" "$sha" <<'PYTHON'
import json,sys,pathlib
cfg=json.load(open("pr67.json"))
cfg["tool"]=sys.argv[2]
cfg["probe"]=str(pathlib.Path(cfg["probe"]).resolve())
cfg["repairs"]={k:str(pathlib.Path(v).resolve()) for k,v in cfg["repairs"].items()}
pathlib.Path(sys.argv[1]).write_text(json.dumps(cfg))
PYTHON
python3 -B ../runner.py verify --source "$SOURCE" --tool "$TOOL" --config "$out/config.json" --out "$out/full"
python3 -IB analyze.py "$out/full/bundle" "$out/full/run"
python3 -IB benchmark.py "$out/bench" --bundle "$out/full/bundle"
bash native.sh "$SOURCE" "$out"
python3 -IB audit.py "$out/full/bundle" "$out/full/run" --native "$out/native" --coordinator-sha256 "$sha"
python3 -B ../runner.py verify --replay "$out/full/bundle" --out "$out/replay"
```

The benchmark uses trimmed historical transcripts. To repeat the historical builds' execution schedules, pass --live with HISTORICAL_41061BC_BINARY and MERGED_BDC22236_BINARY set to the exact binaries matching the fixture SHA-256 values. The older build was dirty and cannot be recreated from the short revision alone.

Use summary.json for the decision and events.jsonl for scheduling and evidence hashes. Per-request JSON records contain command timings, artifact identities, unit output, probe results and errors. The analyzer verifies event and result files and reduces the rows again. Preparation pins the policy, replay, transport, analyzer and audit code in plan.json. Replay, analysis and audit reject code drift. Older plans lacking those pins need fresh preparation. Each probe must return a nonempty evidence object. With the pr67 evidence profile, review probes must include structured test identities, actual and expected outcomes, exit status, replay result and approval eligibility. The separate audit checks the PR-specific expectations, original edit, contract test block, test identities and native reports. Keep the plan and evidence under trusted control.

## Add a claim

Copy `pr67.json`, set full base and head commit IDs, SHA-256 of the trusted coordinator, package, binary, required test IDs, expected probe names, image tag and paths relative to the config. Use `runner.py verify --config FILE --source REPO --tool BINARY --out NEW_DIRECTORY`. This prototype handles existing text file edits via unified patches, a root Cargo manifest and a single Rust binary test target. The image must already contain the lockfile dependencies. General repository bootstrapping and arbitrary agent prompts are outside this interface.

The trusted Python probe defines `run(binary, baseline, report)`. Call `report(name, ok, evidence)` once for each expected observation in order. Use a boolean for a genuine behavioral result. Raise an exception on missing prerequisites, unexpected test identity or a broken control. Include the command, actual and expected behavior in the evidence. The PR 67 probe compares the earlier standard verifier with the new review command. It requires test identity from persisted baseline logs and structured review output, checks base and Delta pins and checks replay and approval behavior. It uses the skeleton backend for fixture deletion because the unprivileged Linux worker cannot mount an overlay.

## Decision and execution model

1. Snapshot the two Git objects in a private repo. Compare Git exports against Vepo projections of base, head and each repair, including file bytes, symlinks and executable bits. A projection mismatch stops preparation.
2. Bind each request to a plan hash, role, attempt and deadline. Each worker gets a unique nonce. Stream the source, worker and probe to a disposable container with UID 1000, networking disabled, dropped capabilities and no host mounts. Each job gets its own writable layer. The limit is four CPUs, 384 processes and 4 GiB subject to the Docker VM's smaller budget.
3. Resolve Cargo executables from build messages. Inventory the unit target and run it directly. Require exact test identities, counts, successful status, no skips, stable executable digests and unchanged source. Preserve failing evidence even when a later probe succeeds.
4. Repeat each role with an empty build target. Require distinct execution records, matching outcomes and identical executable hashes. Only a passing base and reproducibly regressing head confirm the finding. A repair must preserve the head tests and pass all probes twice. CLI success requires a confirmed claim and at least one accepted repair. Other outcomes return nonzero. Inspect the summary to distinguish rejection from incomplete evidence.
5. Exact duplicate requests within one batch can share a future. The event records the original ID. No persistent verdict cache is consulted. Distinct attempts always execute separately. Use `--workers 2` only with sufficient memory. The default is one full builder.

## Trust and scope

Use reviewed inputs. The trusted probe, worker and program under test share an OS identity. Executable hashes, test names and log parsing catch accidental mixups but cannot prove honest behavior from malicious code. The host runs projection commands and the optional native scripts directly. Reports include local paths and process output. Keep them private and review before sharing. Command excerpts are bounded, while the unit transcript is retained in full. The fixed probe set cannot cover arbitrary repairs, changes to test bodies, all compiler diagnostics or every workspace package.
