# A compressed full target can beat selective transfer

The index-first design fails its one-query forecast on every Git triple. Same whole-path, known input versions and CLI queries as fallback167. Local simulation using Zstandard 1.5.7 level 9 and both local projections. Bytes are actual serialized message lengths, expected lengths for uniform k-subsets rounded. No external transport or timing experiment.

|Triple|Complete projection, one frame|Complete projection, per file|Index-first fixed bytes|Mean one query|Mean ten|All CLI names|
|---|---:|---:|---:|---:|---:|---:|
|021|88591|6862|9212|12412.38|13422.24|14757|
|604|10325|12758|7346|9341.38|13207.68|19281|
|513|6635|8400|6557|9833.92|11476.57|14354|

For 604 one-query savings vs the better full method are just 9.53%. Elsewhere even this loses. For 021 fixed bytes alone exceed full synchronization. This negates a naive inference from the large raw source volumes in fallback167. The complete projection is stronger than serving selected observations and can serve all future requests. Empty files count as absent.

## Contract

A trusted producer knows both local Rust projections and the target. A consumer already has the two local projections. Include three 20-byte Git identifiers and one protocol byte. Full transfer picks either a deterministic sorted path/blob stream compressed plain or with an old, new or concatenated two-donor dictionary in either order, or a compressed action list with payload per residual path. Each such blob uses the shortest frame among plain and both path-local dictionaries. Frames include a decoder selector where variable and a four-byte payload length. See [Zstandard dictionary API](https://raw.githubusercontent.com/facebook/zstd/dev/lib/zstd.h). No target-trained dictionary is assumed.

Index-first sends a compressed JSON list of target CLI names and path exceptions to using old, with both rejection masks and the opcode if both fail. Consumer chooses by batch, sends back a bitmap and receives requested frames. Every bill includes that index and bitmap once, no amortization. A separate producer-side comparison sends the requested compressed name list and only the selected action list and frames. It uses the same choice rule. On eight sampled singleton batches per triple (seed 17201), producer means 4169.25,1930,3629.75 beat both full methods. Eight sampled size-ten means 5622.625,5754,5619 also win. These are small samples with request names assumed available to the requester. Explicitly listing every name costs more, and an all-names shortcut was not tested here. Sol wire172 flagged comparator task strength and metadata.

Round-tripped complete projections by both codecs, covering every residual file. Checked selected mixtures for sixteen random batches plus full demand per triple by comparing actual per-path bytes to the supplied alternatives and traversing the actual call graph. No binding, build or lexical claim. Zstd calls 110,125,92 compressed frames including alternatives with 56160313,42741049,42230562 cumulative input and dictionary bytes. The source scan, manifest generation, local donor availability and round trips are real costs outside the byte comparison. Trusted bounded data only.

Private 05a96788803cfc321f71cb1e9a7abbc9392f0c365551afa84f50838f9fa0777a, exact pins tracefit164. CPython 3.13.12 and local libzstd. From Slot bash "$E/replay.sh" for wire172 with obligations11 and search14 caches. Stages exercised separately and syntax checked. Evidence e40d3754d809733a1a347e6cd0652378039f32471ea7e83a9c8eddaa51a4b356. Next use local spelling and path dictionaries to avoid repeated names, compare a similarly compact complete projection and quantify producer-side singleton means exactly.
