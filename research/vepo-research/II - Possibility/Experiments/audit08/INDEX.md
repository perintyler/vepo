# Possibility research guide

All runs are private. Each directory below contains its own prospective plan, explicit bounds, replay, report and evidence hashes. The release tool shared cut01 internally in round one. cover07 is sealed for a later Director release. Look at REPORT.md before using an algorithm. The observation contract determines whether a result is sound.

## What the algorithms support

| Question | Structural leverage | Evidence |
|---|---|---|
| Can the edits create a forbidden literal? | Prefix matcher functions over contiguous assigned runs. Fixed source order is cheap. Out-of-order cuts can require a quadratic factor in pattern length per run. | [cut01](../cut01/REPORT.md) |
| Which combination puts a passing line at one absolute position? | Every present line has a unique supplying block. Group repeated choices into length contributions and share knapsack calculations between suppliers. | [rank02](../rank02/REPORT.md) |
| Which edits actually change the answer? | Compute every flip count and a minimal witness using paired lengths and one differing bit. Keep continuations unreachable from identical choices. | [pivot03](../pivot03/REPORT.md) |
| What if hundreds of positions are checked together? | Project to a basis of possible prefix shifts. Within one shift, exclusions act on individual bits. High-dimensional tautologies can still be expensive. | [suite04](../suite04/REPORT.md) |
| Do identical files stay interchangeable under a merge? | No. One representative can lose every ancestry membership bit needed by a future revert. Preserve the ancestry contract. | [exchange05](../exchange05/REPORT.md) |
| Can a low-degree premise be certified? | Sum squared differences over coordinate faces via paired distances. High degree can coexist with a compact solver. | [degree06](../degree06/REPORT.md) |
| How many constrained experiments are necessary? | For a stable per-line label, compute cheap witnesses for exact target inputs. Vector outputs lead to set cover even with one shift. | [cover07](../cover07/REPORT.md) |
| What if a fixed key hides one extra bit? | Boolean degree one has an exact adaptive query capacity. A first empty query can cost one additional call. | [side09](../side09/REPORT.md) |

## Reproduce

On the assigned Slot with the pinned revisions still readable, run

    A="$HOME/repos/vepo-research/II - Possibility/Experiments/audit08"
    python3.13 -B "$A/verify.py"
    bash "$A/replay.sh"
    python3.13 -B "$A/check_receipts.py"

The replay uses the CLI for pinned reads and creates isolated repositories in TMPDIR for the native ancestry and coverage fixtures. Receipts vary with provenance. It does not run the configured whole-repository gate. That gate has separate logs in gates02. No laptop timing comparisons were made. Keep test count, graph size, retained points, discovery work and inferred experimental calls separate.

## How far to generalize

The bounded source experiments reassemble exact bytes of one file between two real revisions. They have no model of compilation, tests, semantics or conflict-free adoption. The merge witness actually invokes native composition. Its result is about one fixed family and observer. If edits or history can affect a supposedly fixed black box, the coverage proof no longer applies. For example, a new dependency on the next line can invalidate every result sharing the original key. Arithmetic upper bounds assume explicit alternatives and distinguish numeric budget from encoded input length. None of the experiments proves priority, elapsed-time improvement or general project productivity.

## Verification record

All eight reports have frozen UTC and SHA-256 receipts. The initial audit replay covers seven runs. The independently replayed side09 was added to the combined script after its own checks passed. The saved Slot contains the first two reusable kernels, direct tests, projection fixtures and documentation. Subsequent independent experiments remain in the private program directory. Five direct experiment suites total 20 tests, repeated tests under the saved Slot are counted separately. Native ancestry and degree checks use executable assertions. Exact outputs are in the respective evidence manifests.

Both full configured checks in gates02 ended with exit 101. The CLI warned that Cargo.lock differed from the host. Formatting and Clippy passed. Each test run had 98 passes before stopping on three capture_off_isolation failures. See gates.jsonl for the exact suite inventory. Two nested sandbox applications returned operation not permitted and one test could not find a file. The same pattern occurs on the initial shared control described by Foundations and the Director. The cause of the third failure was not independently isolated. The later suites were unrun. No test or sandbox setting was changed to bypass a failure. Builds were limited to one job and one test thread per the shared host window.

At launch CLI and MCP were clean 2bb27f6 and live upstream matched. Nested configured tests also emitted d6036f2-dirty events, triggering the mixed-build alert. The clean pin was preserved. The failed Git-revision JSON read was resolved with plain exact Git reads plus MCP byte checks. Use the scoped current baseline verifier. The original shared startup verifier ran twice, including the resume-form retry, before the Director reported it indirectly read paused protocol files. No paused study was run or edited. The corrected verifier passed on this role.

Inference costs by author are unknown. The active thread goal meter read 382,508 tokens at an intermediate snapshot. It does not allocate those tokens to individual runs or reviewers. Relative work comparisons use algorithm-specific counts.
