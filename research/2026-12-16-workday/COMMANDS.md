# Replaying the pilot

The UTC timestamps in the JSON rows refer to remote machines. JSONL files include the release binary, script hash, fixture commit, tool versions and load record. The subdirectories `mac` and `linux` identify the runner. The only computations run on the laptop were orchestration, report generation, reading and formatting checks. Keep fixture execution on dedicated remote infrastructure.

The clean Rust binary on both machines came from `git clone --depth 1 https://github.com/perintyler/vepo.git repo`, verified at 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b, then `cargo build --release --locked --bin vepo`. The Python experiments were transferred separately after the build. See prep.sh for the three fixture pins and tools.sh for auxiliary tools. The initial Debian Git 2.39.5 could not run jj or Worktrunk. The pilot switched to a user-local Git 2.50.1 for all methods. The Mac uses system Git. The first kernel checkout on the Mac had 13 unexpected modifications on case-insensitive APFS. Runs use a fresh clone and temporary directories inside a case-sensitive APFS sparse image under the experiment's .noindex directory. The CRC run uses this same image. The Mac checks quietness before each group and waits when load is above 1.5. Load observations during groups include the benchmark's own work.

## Workday commands

Use a clean remote workspace with enough free storage for a common checkout and up to 16 kernel checkouts or 64 small ones. Copy the harness folder and keep the repo binary and fixtures separately. All commands below assume a POSIX shell. On macOS use `case.noindex/linux` and `case.noindex/tmp` for the kernel runs. Set PATH to include auxiliary binaries. Output files must be new.

```sh
python3 -B harness/workday_v1.py rg rg --vepo repo/target/release/vepo --work tmp --out trial-rg.jsonl --tasks 1 2 4 16 --visits 32 --rounds 2
python3 -B harness/workday_v1.py vue vue --vepo repo/target/release/vepo --work tmp --out trial-vue.jsonl --tasks 1 2 4 16 --visits 32 --rounds 2
python3 -B harness/workday_v1.py linux linux --vepo repo/target/release/vepo --work tmp --out trial-linux.jsonl --tasks 4 16 --visits 32 --rounds 1
python3 -B harness/prewarm.py rg rg --vepo repo/target/release/vepo --work tmp --out scale64.jsonl --tasks 64 --visits 128 --rounds 1 --methods vepo retained plain live
```

For the smaller follow-ups see each row's `script` hash, `fixture`, `n`, `method`, `iteration`, `execute` and the length of `steps`. Use `--no-prewarm` only if the JSON explicitly says `prewarm=false`. Versions named workday_exec, prewarm and workday_calls successively add live worker and execution probes, disabling search prewarming, and individual CLI timings. The original remote scripts were launched from repo/scripts with the common helpers alongside. Smoke files record setup attempts. They are excluded from the explorer. The first smoke before sampler changes does not include the Watchman socket in its matching rule.

Time a visit from selection through editing and checking the new task marker. The byte check before the edit asserts that the previous version survived. Include the cost of switching out of the previous task. Timing excludes the sibling byte check before and after the visit. Reassignment and same-task distributions are separate. Each pair uses two worker lanes with one foreground operation at a time. All methods start from a complete primary checkout. Sparse Git can reduce the size of this original tree by changing what is materialized. Treat volume deltas as estimates, particularly when unrelated changes are visible.

## Interaction commands

Reproduce in a fresh VM with trusted upstream snapshots and a Python virtual environment. Use the pinned heads in interaction_bench.py with 600 commits of clone depth. Keep the original folder names. Archive logs and dependency versions alongside the JSON.

```sh
py/bin/python -B harness/interaction_bench.py --out controlled.json
py/bin/python -B harness/interaction_bench.py --out history.json --history click jinja --count 6
```

Run `python3 render.py` to rebuild the workday explorer and CSV from the archives. It checks the script digests, task sequence and directory counts. Excluded attempts are recorded in excluded.json. No timing in this pilot constitutes publication-grade proof.

### Follow-ups and verification

[Schedule index](REPLAY.md) lists every measured group by host. Run `python3 replay_index.py` to regenerate the index from the JSONL records. The matched script adds `--preserve-primary`. The Linux kernel and ripgrep matched batches reran the two recycling methods only. The btrfs diagnostic used a temporary 5 GB loopback filesystem on ext4, with the fixture and working directory on the same mount. The APFS kernel image on RentAMac was 55 GiB. The preserved-primary Vue group used the native APFS volume.

The workflow helper in the harness directory has the original guard against a fake Git monitor token and explicit connection failure. The final helper in final/scripts additionally rejects other filesystem-monitor IPC errors. The stricter rule was tested separately. Monitor traces were checked while running and were not saved for retrospective reclassification. The smoke archives include earlier experiments. Do not aggregate smoke data.

The first Linux test run used an incomplete scripts-only directory and failed archive and dependency checks. The final run used the full repository archive with the latest scripts. Reproduce from the root of that checkout on the remote host.

```sh
(cd scripts && python3 -B -m unittest -v test_workday_research test_git_workflow_bench)
```

The offline verifier checks the number of scheduled visits, the classification of same-task visits, monitor labels, graph labels and references. Rebuild the summary and then run `python3 verify.py`. The HTML explorer is self-contained. A browser can open it from disk. Each return chart uses only visits requiring a new task in that worker lane. The p50 printed by the original CLI mixes same-task and parked visits. Avoid using the CLI number for either purpose.
