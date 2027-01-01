# Reproduce and audit

## Offline from the assigned Vepo Slot

Use Python 3.12+ with tar extraction filters, Git with `merge-tree --write-tree`, Bash, standard Unix tools and the five historical objects in [anchors](inputs/anchors.txt). Tested with Python 3.14.7, Git 2.53.0 and macOS. Remain in the assigned Slot. No checkout, staging or store required. Local execution below reconstructs files and audits saved evidence only.

```sh
D=/Users/tyler/repos/vepo/research/2026-12-16-changing-pr
python3 -B "$D/tools/audit.py"
# Optionally check original records while the listed archives still exist
python3 -B "$D/tools/audit.py" --origins
```

The optional check prints missing or changed origins and skips test-name re-extraction if there are differences. The unmodified archive can still be audited offline without them. [Manifest](inputs/manifest.tsv) has UTC reads, originating mtime, copy path if retained and SHA-256. [Anchors](inputs/anchors.txt) give commit, tree, SHA-256 over raw commit content, then parents. [Git evidence](evidence/git.txt) records subjects and original time offsets. [PR metadata](evidence/pr.json) is a reduced read-only snapshot. Locks include absolute archive paths.

1. [trees.py](tools/trees.py) uses `git archive` of G, ordinary plain-file `git apply --no-index` in disposable directories and a temporary Git object directory for merge-tree. It recursively hashes canonical Git blob and tree encodings, including names, symlink targets, executable modes and absence. No submodules or non-UTF-8 source names in this input. It compares G against Git and D against the simulated merge. Sequential M + MP + PL + LW + WC reproduces P, L, W and C at each boundary. Do not apply cumulative versions atop each other.
2. [combine.py](tools/combine.py) checks intersecting changed files using `git merge-file -p --diff3`, with G in the middle. Conflict coordinates are in merged output. This scoped comparison is adequate for these shared existing files. There were no colliding added paths. [follow.py](tools/follow.py) adds CU and the separate control UCtl to C, verifies U standalone, and constructs J as described in the review. For source inspection use `DEST=$(mktemp -d)`, export it, run these three scripts in order passing `"$DEST"` to the latter two. Delete only that fresh directory afterward.
3. [check.py](tools/check.py) reconciles run hashes, test modules, unchanged controls, and independently recalculates expected probe inputs. [inventory.py](tools/inventory.py) extracts exact Rust test names and checks inclusion between reports. `archive.py` and `pin.py` are the original acquisition code, which writes snapshots or appends records. Do not rerun these collectors on the sealed archive. Log counts sum the first three result fields of lines beginning `test result:`. [Plain alternative](tools/plain.sh) needs no generated table. [Ledger](adjudication/ledger.tsv) uses the previous cumulative tree for a step's base and G for the lift. B's cutoff is the underlying draft's publication time, U and J use U's mtime. The combined and simulated checks happened later. Evidence column paths are relative to this archive. Missing reviewer sources indicate an unscored control or follow-up.

## What ran on the rental

Read the existing private RentAMac README before any future use. Check availability, load and other jobs. Use the pinned SSH config without weakening host checks, existing offline Rust cache, a unique private directory ending in .noindex and separate home, data, pool, temp, build and fixture paths. No local builds, candidate tests or timings. The one new comparison was on **C**, independent of earlier archived results. It uses a source archive without Git build provenance. Release validation would require a separate clean build. No binary was installed. A two-job offline build used a private copy of the cached registry. Build-source manifest excludes tests and unrelated repository content. The fixture uses Vepo's one-file root via a minimal bundle of existing objects.

Example exact sequence from Slot 0 for a future authorized isolated diagnostic when the rental is available. Run with Bash. Use a fresh local scratch directory and remote run name. Do not reuse the archived directory name.

```bash
set -eu
D=/Users/tyler/repos/vepo/research/2026-12-16-changing-pr
F=/Users/tyler/repos/vepo/research/rentamac/ssh_config
export DEST="$(mktemp -d "${TMPDIR%/}/changing-pr.XXXXXXXX")"
R="work/$(basename "$DEST").noindex"
python3 -B "$D/tools/trees.py"
bash "$D/tools/pack.sh" "$DEST"
diff "$D/evidence/remote-inputs.txt" "$DEST/hashes"
ssh -F "$F" -o BatchMode=yes rmac "umask 077; mkdir '$R'"
scp -q -F "$F" "$DEST/payload.tgz" "$DEST/hashes" "$D/tools/build.sh" "$D/tools/probe.py" rmac:"$R/"
ssh -F "$F" -o BatchMode=yes rmac "cd '$R' && tar -xzf payload.tgz && bash build.sh > build.log 2>&1 && tail -6 build.log"
ssh -F "$F" -o BatchMode=yes rmac "cd '$R' && python3 -I -B probe.py a" > "$DEST/probe.log"
ssh -F "$F" -o BatchMode=yes rmac "cd '$R' && shasum -a 256 -c hashes && tail -6 build.log"
```

The original run transferred the probe separately after build. [Probe source](tools/probe.py) includes command arguments, no daemon or lease requests, no external service, child directory identity and SHA-256. Confirm the actual inputs as in [check.py](tools/check.py). Record only redacted evidence, verify scoped processes are gone, then remove the exact created remote directory and local scratch after retrieval. Actual run cleanup [confirmed](evidence/cleanup.txt). No remaining rental processes, leases or files identified. No timing used. The CLI prints its own phase fields incidentally.

## Historical checks and remaining tests

These are archived commands for isolated rental builds, **not** part of the offline audit. No repeat of archived suites here. Use fresh dependency-compatible build roots per revision. Environment, control differences, filtered tests and failed attempts matter. See [results](evidence/counts.tsv) and [limits](evidence/findings.md). Standard Rust checks were documented as follows.

```sh
# M through C workspace
cargo test --offline --locked --workspace --no-fail-fast -- --test-threads=2
# M and P focused
cargo test --offline --locked -p vepo-cli --test verification_boundary -- --nocapture --test-threads=1
cargo test --offline --locked -p vepo-cli --test spec_surface --test verification_boundary -- --nocapture --test-threads=1
# L, W and C respectively
cargo test --offline --locked -p vepo-cli --test verification_boundary rebase_links -- --nocapture --test-threads=1
cargo test --offline --locked -p vepo-cli --test verification_boundary warm_pool -- --nocapture --test-threads=1
cargo test --offline --locked -p vepo-cli --test verification_boundary capture_save -- --nocapture --test-threads=1
# U targeted and proposed repeat for J
cargo test --locked --offline -p vepo-cli --test publication_race workspace_publication -- --nocapture --test-threads=1
cargo test --locked --offline -p vepo-cli --test publication_race --test workspace_switch --test verification_boundary --test capture_off_isolation -- --test-threads=2
cargo test --locked --offline -p vepo-core --lib gc_ -- --test-threads=1
```

For a future editor control, use two fresh copies of the tiny fixture with a tracked regular GOAL.md. On each create one named line. A one-shot child in one copy and an editor script in the other replace GOAL.md with a symlink to `marker`, then exit. Check the saved projection with an independent lstat and readlink, inspect cleanup and preserve working bytes on failure. Expect the one-shot case to save the link. Refuse assurance on the editor case unless the saved type or an intact recoverable copy is proved. The frozen editor prediction is in [Y3](baseline/3.md). No such comparison was run.
