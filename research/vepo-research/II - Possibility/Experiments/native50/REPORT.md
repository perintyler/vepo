# Native syntax over every nearest lexical source

Under the fixed Vepo Rust syntax predicate on successfully acquired changed-file projections, **none of the 552 closest lexical masks is issue-free**. Exactly one path can change a diagnostic flag within any of these three optimal sets. No statement about type safety, compilation, native correctness of the parser, dynamic acquisition or unchanged files follows.

|Triple|optimal cost|optima|flagged changed paths → masks|keys|ordinary path occurrences if scanned separately|
|---|---:|---:|---|---:|---:|
|021|12243|512|17 → 256, 18 → 256|176|77312|
|604|9541|32|11 → 32|86|2560|
|513|5862|8|9 → 8|60|448|

On 021 the changing path is crates/vepo-mcp/src/lib.rs. This is a diagnostic tie-break, without changing the primary distance. There can be inherited issues or parser false positives (borrow16). This experiment deliberately counts all flagged changed paths. Endpoints were not independently checked here.

## Controls and accounting

Correction to the last paragraph of observe49. The original subtotals 176+86+60 sum to **322**, not 338. The first staging check caught the arithmetic error before native use. After a dated amendment all three circuits and file projections were regenerated. Each of the 322 staged files matched its first copy exactly. Discovery and staging therefore ran twice. Their combined source length for one run is 17956556 bytes. Files with inconsistent or absent acquisition would invalidate the trial. Empty bytes represent absence. The key consists of triple, changed path and local mask. In the fixture each key has a dedicated synthetic .rs path. Fixed Rust grammar and projection bytes define the observation. This does not transfer namespace availability or cache behavior from the fixture to the original revision.

The clean 2bb27f6 CLI used a guarded temporary fixture c11041b9da55c893fa5fa76f85d798ad5d329370c7e0c9bbedaa53cb21fcf074 → 46e5dc859073499a87eb297ab88488276037755008ab3ce8fee37341ec8bad07. Every update used expected full ID, missing-file guards and ref checks. Verified immutable saved bytes, path set, modes and identity. Setup and verification took 345 fixture Vepo commands. Each of two separate ordinary syntax streams used 21 requests, 322 path entries and 270 reported parses. Second order reversed. All row IDs, grammar, modes, paths, issue labels and statuses agreed. The 270 distinct SHA-256 fingerprints agree in number with reported parses. No physical object-read count inferred. There were 65 flagged keys. The comparison 80320 separate path occurrences versus 322 projected entries is a logical query count. Actual 644 entries include cold replay. No timing or claim of avoiding 80320 parses. See [Tree-sitter](https://tree-sitter.github.io/tree-sitter/) for syntax context.

## Joint proof

By observe49, each path table includes every local mask extending to a global optimum. Within this domain, paths with one issue value contribute constants. For a varying path retain only the equality representatives varying over its local masks. These bits distinguish its attainable optimal local patterns. Assign zero contribution to unused table entries. Express the resulting indicator by finite differences on the local cube. Re-eliminate with the original source distance multiplied by 512 plus these diagnostic terms. Each source has fewer than 512 changed paths, and primary cost is integral, so no nonoptimal mask can tie a primary optimum even if assigned arbitrary zero-one indicators. The maximum variation is bounded by the number of variable paths, at most one here. Thus the first 33 coefficients of the new objective include all primary optima. Their sum matched each previous optimum multiplicity.

The only extra local table had eight rows. Induced width remained four, with 3640,2906,2200 elimination rows. An independent loop decoded all 552 optimal bit masks and recomputed issue flags by table lookup as a small control. It did not build all those source trees. One selected witness per frame was rematerialized, checked against its immutable path hashes, independently rescanned for lexical compliance and rescored by pairwise LCS. Sol native_scope stressed joint conditioning. For optimal masks 00 and 11 with one flag per on bit, multiplying the two marginal tables would invent two impossible one-flag states. Compare [bucket elimination](https://ics.uci.edu/~dechter/publications/r48b.pdf). The added result is a native tie-break distribution at the exact joint minimum, not a new parser method.

## Replay

CPython 3.13.12, unchanged private Delta d783ddb9fe01fe19b6c22a0318177e7e4093b4ca3e3d9fed98e11d2985ab3eba on Git d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 2eae84270b3d635a0c125438f707857a47e1d2198edd44f466a92275489c7bc0. Adjacent observe49 evidence 05b2726546d3b1be92fa3662e45b58127f603a3a853df6aa58bc54f26410c6d2. From assigned Slot run bash "$E/replay.sh" with E the native50 folder and optional two cache roots. Uses a fresh disposable TMPDIR fixture. Script syntax and constituent commands checked separately. Full Git pairs and targets

    021 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b d6036f206787580a4b0f6d8548b43e1579589ecf 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94
    604 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99
    513 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 551a7f51a598cfb1e99f026dfd95590e8cd4e543 d6a66552d3a40af452bba197cec284890bd8ccb9

Next distinguish unavoidable inherited diagnostics from those at paths clean in both endpoints. Test whether a single failing path can certify a lower bound on the price of repair over every globally near-optimal state.
