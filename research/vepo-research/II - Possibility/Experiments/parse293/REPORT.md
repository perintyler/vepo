# Rustfmt accepted all twelve intermediate buffers

Private 7901cb36f90c53497398e3d771458dbcb5a50b00742189e90d4fd4643de67893. The pack292 route bf4e7c4ec664ca94308804483a238ac5d32c119c2ce1b2596281ab4e98a96662 between Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b and d6036f206787580a4b0f6d8548b43e1579589ecf. Reconstruct every partial file from its original byte spans with digest checking. Give old, intermediate and new bytes individually to [rustfmt](https://github.com/rust-lang/rustfmt) on stdin in a temporary directory with empty configuration, edition 2021, output to stdout. All nonempty inputs produced output with successful exit. Absent old sides were exercised as empty input.

Both intermediate paths with Tree-sitter flags were accepted. No additional rejection appeared, contrary to prediction. For paths 12,17,131 the partial output matched input byte-for-byte. The other nine intermediate buffers changed under formatting. No formatted result was written back. Exact rustfmt 1.8.0-stable (01f6ddf758 2026-02-11), executable SHA-256 c62df63e460313be5b330d02ee95735fb170f5e57f7211606bc145ce3c09f9a5. Thirty-nine serial calls including controls consumed 1778598 input bytes.

As Sol suggested, an unclosed function failed while a call to missing_symbol passed. Formatting a standalone buffer provides no proof about type checking, module files or binding. In particular some intermediates are very small. Next test for missing top-level Rust module files at every boundary.

From Slot set E here and run bash "$E/replay.sh" with obligations11 cache. One pass, wrapper syntax checked. Evidence 93ad62e85ba4cf89c894ccd961190cd1672d34ec593e548bb283b2f49172dd5a.
