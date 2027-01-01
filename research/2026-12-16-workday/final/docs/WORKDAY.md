# Workday and interaction pilots

These experiments are intended to guide product decisions. Both take the machine lock in `scripts/bench_guard.py`. Run them on a dedicated remote machine. Save the raw output and guard log, including failed attempts. A single run or a noisy run is exploratory.

## Workday

Start with an ordinary local clone under each of `rg`, `vue` and `linux`. The fixture commits are in `scripts/workday_bench.py` and `scripts/git_workflow_bench.py`. Confirm the commit object is present (a shallow fetch at the pin is enough). Use a case-sensitive volume for the kernel, including the working area and HOME the harness creates. Build a clean, locked release binary before changing the harness. Install Git, Watchman and Perl on Linux, jj and Worktrunk. Record versions and CPU load. A private Watchman instance or Git's builtin monitor is used for tuned rows where available. A missing monitor is labelled in the JSON. Check the `monitor` field and exclude unverified rows from tuned comparisons.

Example invocation from the repository root on an idle remote machine with fixtures in a sibling directory:

```sh
python3 -B scripts/workday_bench.py rg ../rg --vepo target/release/vepo \
  --work ../scratch --out ../rg.jsonl --tasks 1 2 4 16 --visits 32 --rounds 3
python3 -B scripts/workday_bench.py linux ../linux --vepo target/release/vepo \
  --work ../scratch --out ../crc.jsonl --tasks 4 --visits 8 --rounds 1 \
  --methods vepo live plain retained --execute
```

Use a fresh output filename. Ensure adequate free space for the longest retained-directory run. Check the source volume and process table between groups. The harness writes only in disposable clones and temporary HOME directories during a run. Use trusted fixture trees and executables. Run the ripgrep build with a populated Cargo registry (`cargo fetch --locked` in the pinned source). The other execution probes require a C compiler and Node with `stripTypeScriptTypes` respectively.

### Read the results

Every method starts with the same primary checkout. One worker is used at N=1 and two for larger N. The scheduled visits are serial, representing one operator with two active directories. Every task gets a distinct edit during setup. The operator then visits both workers twice before moving to the next pair. For 64 tasks choose at least 128 visits. At N=1 or N=2 there is no reassignment. `same` means the previous task in that lane was the same. Split these visits from returns after other work. A combined median can fall between two very different distributions.

- `vepo` releases the outgoing Slot and creates or reacquires the incoming one. `live` is an experimental sequence. It syncs a stable worker, forks its checkpoint to the old task, forks the desired state onto the worker, then syncs again. Forced forks are confined to the fresh benchmark repository. Compare `--no-prewarm` separately.
- `plain` uses the original checkout and, with two workers, one additional worktree. It checkpoints into local branches. `recycled` adds tuning. `sparse` additionally keeps the cone for the selected source path. A sparse directory cannot serve every full-tree task.
- `retained`, `wt` and `jj` keep one directory per task with uncommitted bytes, using tuned Git worktrees, Worktrunk and jj workspaces respectively. They resume by directory path. They need no save on the way out. These rows demonstrate the price of keeping everything live.

Run `plain` and `recycled` again with `--preserve-primary` to give each worker an additional worktree. The primary checkout then remains untouched in every method. The ordinary recycling configuration counts the primary as its first worker and therefore needs one fewer additional directory. Switching an existing full checkout to a sparse cone can even reduce total disk use. The optional `selection_calls` field breaks selection down by CLI invocation. It omits checkpointing at the end of the run.

Before editing, compare the selected source to the expected bytes and check that its file mode is regular and non-executable. Recheck both active files on each visit. Time selection, a small source edit, and readback by a fresh process. For `--execute`, also compile and run the kernel CRC64 generator, build offline and examine ripgrep's no-pattern diagnostic, or execute Vue's shared TypeScript module with its makeMap dependency and verify camelize. Each executable probe must return the current task marker. Cargo outputs are isolated per worker, with two output paths shared across visits to that method. The Vue probe needs no pnpm install. None of these checks covers an entire project suite. Verify the saved source again in every task at the end. Any exception invalidates the row.

`setup_ms` covers first visits. `steps` holds individual visits. `audit_ms` includes final checkpoints and validation. `elapsed_s` includes clone setup, monitor validation, sampler wait and directory deletion, so isolate the user-facing steps before attributing end-to-end differences. Disk fields measure changes in volume use since the common checkout was ready, including out-of-tree caches inside temporary HOME. These counters are noisy, especially with APFS, deferred deletes and unrelated activity. A negative delta is inconclusive. Peak disk is sampled between visits. The sampler estimates peak resident memory of related processes, detached CPU time and idle resident memory. It can miss short processes or count shared pages more than once. Inspect quiet timeouts. No full-tree equality, concurrent writer isolation, staged-only recovery or durability claim follows from this experiment.

## Interaction ranking

```sh
python3 -B scripts/interaction_bench.py --out ../pairs.json
python3 -B scripts/interaction_bench.py --history ../click ../jinja --count 6 --out ../history.json
python3 -B -m unittest discover -s scripts -p 'test_workday_research.py'
```

The controlled pilot uses only the standard library. The second command requires trusted Git clones named `click` and `jinja` with the pins in `HISTORY` and their ancestors. Use a dedicated environment with pytest, MarkupSafe, packaging and trio. Run without credentials. Test code from historical commits executes in subprocesses. Temporary directories provide clean sources, not OS isolation.

Predict pair overlap from changed files, changed top-level names, importing a changed module, and reads of a changed binding imported from that module. The AST heuristic covers a subset of Python imports. It does not implement a resolver. Rank flagged pairs first with 100 seeded tie permutations. The history control only recognizes exact prior failures. Unique pairs provide no evidence for learning from repeats. Score the first two suggestions against all nonconflicted pairs, including pairs that fail individually. Mean replay time sums the independently measured cost of the pairs through the first hit. This is a simulation with no check reuse. A hundred tie permutations still represent one constructed fixture.

Require two consistent runs each of the base, each side and their combination, with the same test count. Historical examples take the first eligible two-parent merges among 200 first-parent commits from each pin. Both parents must change source from their common base. Use tests from that base for all four snapshots and check the package import origin. Compare the committed merge tree to Git's automatic merge. Treat conflicts, extra edits and uncertain test results as unknown. Historical merges already accepted upstream are biased toward successes. They can expose false warnings but do not provide a representative estimate of failure frequency or top-two recall. Never use these results to skip checks or to authorize publication.
