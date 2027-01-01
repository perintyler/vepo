# Two clean receipts can describe no common source cut

The same saved Delta and a single resident syntax stream returned a clean file receipt for each of two source paths while the two exact source blobs were never simultaneously readable during the measured outage. Both single-path results matched their baseline file receipts exactly and reported zero parses. Every two-path observation during the same controlled interval reported unavailable with the expected missing object and no file receipts.

| Source state | Two-path response | Single-path response |
| --- | --- | --- |
| Both present before loss | Clean, two file receipts | |
| First only | Unavailable, second missing | First clean |
| Neither present | Unavailable, first missing in forward order and second missing in reverse | |
| Second only | Unavailable, first missing | Second clean |
| Both restored | Clean, exact original report | |

The fixture removed the first blob before restoring the second and synchronously checked the state before and after all nine requests. Both loose objects were distinct and neither a pack nor an alternate object store was present in the disposable repository. The isolated results give separate correct diagnostics. Their union cannot justify claiming that both sources were readable at an instant in the measured interval. The stable all-readable repeat and exact restoration establish common cuts outside that interval.

All five SHA-pinned binaries from the existing comparison agreed. Warm parsing counted two calls on the initial request and zero on the other eight. This records the parser counter, not internal cache-hit traces. The command's acquisition behavior under concurrency within one request is outside the fixture. A fresh Sol independently predicted the ordering requirements and separately replayed the installed pin, validating full reports, object identity and each recorded source bracket.

The preceding fixed-outage experiment showed the benefit of per-path requests for capturing reachable siblings. This experiment establishes a separate limitation for acquisitions whose availability can change between requests. For an observer of evolving software, granular labels and a justified stable acquisition cut are two distinct requirements. Neither rank, content identity, parser reuse nor exact Delta identity can discharge actual source availability for a requested cut. This is a bounded native counterexample and an interface result. [Labeled syntax](../20261219-r3-labeled-syntax/REPORT.md) · [Shared object](../20261219-shared-object-labels/REPORT.md)

The runner is saved in exact child `1d93a93a3d4bcd9e5f97c9275985f016794a2cfbdeb84cae1cf458f476e2f439` with the exact earlier replay helpers. Native syntax confirmed clean nonexecutable Python. The configured single-path check passed formatting. A runtime execution from the extracted saved bytes matched the pre-loss and post-recovery reports.

Replay on the clean installed control with Python 3.13.12. The output path must be absent.

```sh
vepo_cut_probe=$(mktemp -d)
python3.13 -B cut.py "$(command -v vepo)" \
  b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6 \
  2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c "$vepo_cut_probe/cut.json"
```

The runner hashes to `4f6a58017bd34459bcd416895968223358ed0666653ebf2956be537e1b5f3b64`. The primary evidence manifest hashes to `8cbb920156e038c52facbafa35f48e06bcf7231f2ce72f64b4e091f7c0258de3`. [Five-arm manifest](evidence/SHA256SUMS) · [Independent replay](evidence/independent-pin.json) · [Independent checksum](evidence/INDEPENDENT-SHA256)
