# Replay the five graph experiments

Use a disposable remote host with Python 3.9+, Git and SQLite. All source fixtures are defined in these scripts. Use only the trusted archived scripts and known Vepo revision. The programs launch real subprocesses. Do not substitute unreviewed project tests. Copy the Python files, template, base.ignore and two experiment subdirectories to an empty directory under the dedicated runner's work area. Use the RentAMac instructions in the research directory, including a .noindex parent and checking load.

Run these commands in that fresh remote directory. The experiments do not need network access after the release build. Do not use an existing checkout as the scratch directory.

```sh
git clone https://github.com/perintyler/vepo.git repo
git -C repo checkout --detach 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
(cd repo && cargo build --release --locked --bin vepo)
repo/target/release/vepo --version
git -C repo show HEAD:.gitignore | cmp - base.ignore
mkdir -p tmp
export TMPDIR="$PWD/tmp"
python3 -B promises.py >promises.json
python3 -B order/order.py --out order.json
python3 -B contracts/contracts.py >contracts.json
python3 -B graph.py repo/target/release/vepo
python3 -B choices.py repo/target/release/vepo
python3 -B borrow.py repo/target/release/vepo
python3 -B render.py
# With Playwright and Chrome installed, or copy the archived recipes.json for replay
python3 -B export_checks.py lab.html
python3 -B check_recipes.py repo/target/release/vepo
python3 -B audit.py
```

Before viewing the report, copy the research notes and environment record alongside it. The archived HTML contains the results. Clicking through it does not run the experiments. To rebuild from the archived data run only audit.py and render.py. Input changes require new observations.

## What was held constant

- **Rollback.** The Python dashboard changes are four independent edits to different files. Each Vepo reference is local to the disposable repository. All source files requested through Vepo must equal the fixture bytes. We check source before each independent execution, compare two fresh process results and verify that every expected panel appears exactly once per requested page. The cap is external. Removing a change means recomposing the others against the common base. This does not reverse persistent data.
- **Promises.** The outcome universe is every subset of five known cards, including an empty feed. Each card occupies one slot. A pinned card may also be sponsored only in the overlap condition. The proof says nothing about other UI representations.
- **Product choices.** The starting file is Vepo’s own .gitignore from the pinned revision. Eight variants control nested target directories, root dist outputs and log files. One duplicate and one exception exercise vote weighting and unseen behavior. All observations concern untracked fixture files. The script uses Git in fresh repositories and cross-checks two Git commands. These commands may share internal Git behavior. The developer supplies the intended outcome.
- **Migration history.** A fresh SQLite database persists across the transitions along one path. Paths never share a database. A small runner records applied filenames. Final source hashes must match across paths. Inspect the [migration method](order/README.md) for limitations.
- **Borrowed test.** The pricing test lives outside the competing changes. The broad sibling search stops at two siblings. The second replay builds a future Vepo Delta, retrieves its test and applies it to all combinations of the tariff and three compatible siblings, with no test file in the candidate source trees. Conflicting whole-file writes are recorded separately. A fixed assertion and seven additional examples are repeated in fresh processes. See the [contract method](contracts/README.md).

## Interpretation

No benchmark timings are reported. The dashboard and Git policy experiments use release Vepo for source management. To avoid relying on the [known verification defect](../2026-12-16-slot-correctness/README.md), their observations run on independent copies. The other three scripts test hypotheses using bounded fixtures. None implements a production Vepo command.
