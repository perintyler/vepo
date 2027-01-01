# A prefix evidence index on saved syntax probes

The implementation research/foundations/summaries.py materializes prefix counts of disagreements between actual and expected syntax flags on an ordered panel of saved revision and path pairs. A user fixes n positions and a query budget q dividing n. The index can forecast calls to summary records and costs of specific replacement sets without running syntax or model inference. The automatic mode minimizes the larger per-position record count, then the total memberships, among two finite layouts.

Interval mode stores each within-block prefix on blocks of length h=n/q. Rotation implements F199 with exact deduplication of identical supports. A replacement checks inputs and collects all syntax responses before touching the old index, and adjusts exactly those summary counts whose position changed agreement. A given count may change twice in a batch. The reported waves are conflict-free because residues within every record are distinct. Their execution is serial in this reference implementation. As with [local rectangle partitions](https://page.math.tu-berlin.de/~felsner/Paper/loc-bip.pdf), incidence describes the representation. This is a research module for a single owner. It provides no storage durability, linearizable concurrency or runtime estimate.

## Results

On 84 ordered real paths, old and new syntax checks were all clean. The panel changed by replacing sources with new saved IDs and deliberately flipping expected flags. A six-position update and then a full update gave the same prefix answers as independent construction and direct accumulation on both layouts. Results count summary writes, excluding acquisition and panel changes.

| Layout | Records | Peak | All memberships | Six changes | All changes |
|---|---|---|---|---|---|
| Interval | 84 | 42 | 1806 | 169 | 1806 |
| Rotate | 93 | 30 | 1338 | 115 | 1338 |

The changed positions used four and 42 rounds respectively. Actual agreement outcomes are synthetic. Native trials hit their 24-call guard on the last rotating no-op repeat after the equality checks. The sparse rebuild covered two saved IDs and incurred an extra chunk on each layout. The first 24 calls were native. The independent offline emulation of all 26, using the complete clean receipts, confirmed no extra summary writes. Preserve this as a partial native trial. See guard.md.

Nine seeded sizes had five replacement sets each, both layouts checked after each update. A separate scan q=2 to 12, h=1 to 14 found 68 cases where rotation increased the peak and 114 where it increased total memberships. Sol edit_index proposed testing failure, retry and rollback at intermediate prefixes so a final restoration cannot mask stale state. The direct test forces a failed second revision group. An initial fixture accidentally prepended a letter to a parent path segment. The fixture alone was corrected before the successful 188-test run. Both saved gates on the three changed paths passed cargo fmt only with the existing lockfile warning. The example passed, all 86 syntax paths clean.

## Replay

Use python3.13 -B -m unittest discover -s research/foundations -v in the Slot. With PYTHONPATH set to its research/foundations directory run holdout.py, small.py and offline.py by path from the Slot. Retain F194 syntax.json alongside the current receipt. native.py reproduces the guard interruption. New suite, examples and native/offline counts bounded by 2·700000 plus 500000 structural units, holdout 266022 and small 48455. Inference unknown.

Original target e1986d23aeefcb33ed99e73e818b2d1733aaf2dc9d2a18aa191a9a48ac7e9826, first saved 58372ef30cc9bb2191fc8176d40407631decf48644cb021f502eb20fb5cd8e48, final cb61e31bf58ac923ecbf8be97b45591ed51e2eb908acffc2302b893be6f88012, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. Both guarded edits checked by full ID, ref log, MCP and CLI reads and disk modes. Both syncs lifted zero. EVIDENCE.sha256 digest 0ff3c64246df7f89f6c686d7b66d34d8a200d7ebc72e5cf9da1ff488bf3fa453.

Next isolate the missed no-op in a small native regression and distinguish the minimum acquisition needed for label-preserving rebindings from the maintenance burden of changed labels.
