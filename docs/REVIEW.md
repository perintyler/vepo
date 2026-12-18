# Review a saved Delta

A successful command can run the wrong executable. The experimental `review` command runs a trusted oracle on the base and proposed change, checks which tests actually ran, and compares optional repairs. It leaves the original checkout and saved Deltas unchanged.

## Try it

Use a Unix host with Python 3, Git and Rust on PATH. From the Vepo source tree run

```sh
cargo build --locked -p vepo-cli
python3 scripts/review-demo.py --vepo target/debug/vepo
```

The demo prints the private directory it creates. It deliberately runs the base's real Rust test binary against a broken proposal. The binary exits zero after running `only_b`. The proposal requires `only_a`, so the report records `false_pass_detected`. The next run builds the actual proposal, reproduces an assertion failure and compares two repairs. Only the addition repair passes twice. A missing executable demonstrates an inconclusive run. The final run checks the repaired Delta as a new head.

## Review your own change

Use a saved Delta name or full ID for the proposal and each repair. Each repair is a complete alternative on the same Git base. Use `fork` to start from the broken revision. For example, in an initialized project with saved Deltas named proposal and fix, run

```sh
vepo review proposal --base HEAD --repair fix --expect-test tests::adds \
  --replay-clean --out /tmp/my-new-review --json -- cargo test --lib
sh /tmp/my-new-review/replay.sh
```

Specify a new output directory for each review. Omit `--json` for a human summary. Repeat `--repair` and `--expect-test` as needed. The base defaults to HEAD and must match the Delta's recorded base. The base control runs the same command without requiring tests added by the proposal. A failing base blocks approval. A failure on both revisions alone cannot establish that the underlying bugs are identical.

`--replay-clean` repeats the head, including a failing assertion or wrong test. Each repair gets its own run and replay when the first run produced a verdict. The smallest verified repair is ranked by added and removed text lines relative to the proposal, with Delta ID as a tie breaker. This estimate is intended for text changes. A successful repair leaves the original proposal rejected.

## Read and replay evidence

A zero CLI exit means a report was produced. Inspect `approval_eligible`, `approval_blockers` and `reviewer_decision` before acting. Only a fully passing report is eligible for human review. No command grants approval or merges a change.

`report.json` uses the experimental `vepo-review-v1` schema. Rows include source IDs, observed target, BLAKE3 command digest, input digest, Vepo and oracle executable SHA-256, observed test names, status, exit, duration and up to 8 KiB per output stream. Findings link to row IDs. The first detected Cargo test executable is hashed when located inside the private target. For a directly invoked test executable, use `oracle_sha256`. Interpreter hashes identify the interpreter. Keep external scripts, dependencies and toolchains pinned separately.

The replay script runs another review with the recorded Delta IDs, test names, repairs and timeout. Keep the original repository, store, executable and referenced revisions available. A report does not prevent garbage collection. Compare the new report's identities and results with the original. Rebuilt test hashes can vary with build paths. Inspect scripts before running them.

## Scope

- Use trusted projects and commands. The diagnostic backend uses a private source directory for each run and a fresh Cargo target and build directory. It does not isolate network access, services or all external caches. Python 3 supervises the oracle and kills its process group after 120 seconds by default. Set `--timeout-secs 0` to disable the deadline. Setup and detached processes are outside that guarantee.
- Use ordinary Rust libtest output, verbose pytest node IDs or explicit `TEST_PASS:name` and `TEST_FAIL:name` lines. Give exact test names. An unrecognized command without expectations can pass on exit status alone. Text parsing cannot authenticate output from untrusted code. For multiple Cargo executables, narrow the command to a single test target when verifying its binary identity.
- Output filtering covers common secret patterns. Arguments, paths and replay instructions are recorded. Keep credentials out of commands and logs, and inspect evidence before sharing it.
- Review runs locally and sequentially. Independent reviewers can rerun the pinned command. There is no automatic dispatch to other agents or dependency on an MCP owner.
