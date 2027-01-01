# A large rejected Git tree can make a later 35-byte tree miss the cache

A native checked view first read a tiny directory and then a tree with 4,623,035 bytes of Git payload. The large tree exceeded Vepo's 4 MiB descendant capacity limit and was not retained. The same view then successfully read the executable leaf of another tiny directory. A separate matched handle decoded its 35-byte tree into a 4,695,243-byte buffer. The normal view did not retain it. The same heavy path history with the gix freelist disabled retained both tiny trees. A normal view that skipped the heavy path also retained both.

We withheld only the late directory's tree object, leaving its blob and other trees intact. All lanes had already read the exact late leaf bytes and mode. After each lane, we restored the original Git object and twice reacquired that leaf.

| Prior path history | Lookups while late tree held | Trees retained after restoration | Acquisitions on two restored reads |
|---|---|---:|---:|
| Normal, with heavy path | None | 1 | 2, 2 |
| Normal, with heavy path | One unavailable | 1 | 2, 2 |
| Normal, with heavy path | Two unavailable | 2 | 2, 1 |
| Heavy path, gix freelist disabled | One leaf successfully acquired | 2 | 1, 1 |
| Normal, without heavy path | One leaf successfully acquired | 2 | 1, 1 |

Each failed lookup reported the exact absent tree and acquired zero objects. Each retained control read the exact executable leaf with one acquisition even while its tree was absent. After two failed lookups, the restored tree entered the normal cache and its next path walk required only a leaf acquisition. Zero and one failure left it uncached across both restored reads. The retained capacity in the two-failure lane rose from 512 to 702 bytes when the restored tree was admitted.

The code trace explains the threshold through two reusable gix buffers, one for the decoded large tree and one for its entry lookup. Each failed find drops the buffer it took from the freelist. The experiment measures logical byte lengths, a decoded buffer capacity on a separate handle, exact cache entry counts and retained capacity, and Reader-level acquisitions on the actual matched views. It does not inspect the measured views' freelists. The two buffers and their individual lifetimes are inferred from the pinned gix 0.70.0 path and supported by the zero, one and two failure controls.

Exact test-only revision `1eb6820a33a891403b7592c099c7f2c95f5ad10d7b173586c3c0f9bbdebc93b7` passed configured formatting and all-target Clippy across seven crates. One native vepo-direct test passed, with 38 direct tests filtered out. A Sol independently read the saved source and confirmed the archived receipt and SHA-256. The configured gate noted a host Cargo.lock difference. The fixture covers one loose-object repository and its pinned gix implementation. [Registered test](PLAN.md) · [Local configured log checksum](evidence/CONFIGURED-SHA256)

## Independent runner replay

RentAMac verified 280 exact source files and modes from the same guarded Vepo revision. The 1,766,799-byte archive digest was `3a7f8d0d1545cb6e1cfa082856101e39c054cbea5c94b823e97b6f9244c0fb91`. The first offline attempt exited before compilation because the registry cache did not contain `sha2`. The retry fetched dependencies against the existing lockfile and ran the single selected vepo-direct test using Rust 1.100.1. It passed with 38 filtered. All 30 recorded fixture phase rows matched the local run exactly, including both measured allocation capacities and the 2, 2 versus 2, 1 restored reads. Sol independently matched the terminal logs, exact source bytes and checksums. The transfer digest is recorded in both runner receipts. The 1,060 MiB rented scratch directory was removed and a separate SSH check confirmed it absent at 22:56:39 UTC. [Runner evidence](evidence/RENTED-SHA256)
