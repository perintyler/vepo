# Reproduce the behavior comparison

[Findings](README.md) · [Offline review](review.html) · [Task selection](selection.md) · [Recorded selection time](selection.time)

## Inspect the archive

Open review.html in Chrome. Select a case to see source patches and per-attempt JSON. Choosing a behavior reveals a separate unified test diff and its previously recorded replay. Save review JSON to retain an answer. Neither and Leave undecided save a decision without any patch. No network is needed.

From this archive, Python 3 can check the records and rebuild the report without running candidate code.

```sh
python3 -B audit.py
python3 -B render.py
python3 -B ui.py  # optional, needs Python Playwright and Chrome
```

The two Packaging directories of interest are represented by [hash metadata](out_field/hash.json) and [independence metadata](out_field/independent.json). The others are [plans](out_field/plans.json), [dashboard](out_cal/dashboard.json) and [invoice](out_cal/invoice.json). Each JSON has a sibling JSONL recording individual attempts. Original patch inputs are under controls/. The two methods' test diffs are stored separately and checked for equality. The review can export the fixed probe, exact original checks, IDs, source changes, observations and selected patch. These are example-specific Python tests. Integrating them into each repository's test runner requires manual review.

## Remote rerun only

Use the [RentAMac operating notes](../rentamac/README.md). Never benchmark on the workstation. Choose a new empty folder under ~/work ending in .noindex. Transfer the top-level .py, .rs and .sh files and rollback.json there, omitting output directories. The original used macOS 27.0, Apple Git 2.54.0, Python 3.9.6, Rust 1.100.1 and clean Vepo 6b09f9c. The Vepo repository requires its usual authorized access. Run from the new remote folder.

```sh
set -eu
source "$HOME/.cargo/env"
export D="$PWD"
case "$D" in "$HOME"/work/*.noindex) ;; *) exit 1 ;; esac
git init -q repo
git -C repo fetch --depth=1 https://github.com/perintyler/vepo.git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
git -C repo checkout -q --detach FETCH_HEAD
git init -q packaging
git -C packaging fetch --depth=40 https://github.com/pypa/packaging.git a33b2941bf334823ab48b059611158d37da5846e
git -C packaging checkout -q --detach FETCH_HEAD
(cd repo && cargo build --release --locked --bin vepo)
repo/target/release/vepo --version
bash build.sh
uptime
ps -axo pcpu,etime,comm | sort -rn | head -6
```

After the load settles below 1.5 and no other tests or builds are running, run the calibration. Check load and processes again before the field batch. Run sequentially. The archived cal.py is the driver before adding two Packaging patch templates. pilot.py includes those templates and the same synthetic logic.

```sh
python3 -B cal.py out_cal dashboard invoice
uptime
ps -axo pcpu,etime,comm | sort -rn | head -6
# Wait for a quiet machine again.
python3 -B pilot.py out_field plans independent hash
python3 -B controls.py
python3 -B audit.py
```

For only the opening example, use `python3 -B pilot.py one_case hash` in a fresh remote setup. That writes one_case/hash.jsonl and both lookup diffs. The audit and report expect all five cases. Keep Python assertions enabled. Preserve partial logs if the driver stops. Copy outputs back to a new archive, check for active leases, then delete only your own temporary directory. The original rental folder has already been removed.

## Interpretation and scope

- Independent expected manifests are calculated from Git blobs plus fixture bytes or historical source blobs. Each materialized view is walked for paths, executable modes, symlink targets and content, excluding root Git metadata. The check runs only after equality. An isolated Python process uses trusted source and a fixed external probe. Each example uses a pure function, a fresh input object or its own Git process. The intentional cold/warm comparison creates a fresh Version for each branch. This is a controlled fixture runner without a security sandbox.
- Ordinary review starts from direct full source bytes. Git composes same-base temporary commits. Vepo reads exact IDs using a small adapter built in a separate copy. Inputs and repeat counts are identical between previews. The reader assumes existing parent directories and simple file operations. It does not handle general renames or linked parents. Independent replay means fresh materialization and process with two composition paths. A shared harness can still make a shared mistake.
- The real budget was four edits, twelve views, two checks per view and three questions per task per method. The actual counts were 8, 4 and 4 views with two executions each and one proposed question per task. Plans excludes PN, PH, NH, PNH, PNR, PHR, NHR and PNHR because each selects competing replacements. All four combinations per Packaging task ran. No other planned real cases were skipped. The dashboard sampled nine of sixteen sets, omitting A, B, C, D, AD, BD and CD. Invoice was exhaustive only over TCAE, with seven named extra controls and alternatives. Untried combinations carry no verdict.
- The first-controls.py file documents the earlier order that stopped on a conflict. Use controls.py for the separated checks. No conflict was forced. In a future multi-conflict study use an isolated store for each conflicted trial because the strict status guard stops when any unresolved trial remains.
