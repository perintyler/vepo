# The parser can reject a valid ordinary Rust borrow

2026-12-19, borrow16. The native Rust syntax report is not a sound rejection oracle for rustc acceptance. A single-line counterexample is

    pub fn f(raw: u8) { let _ = &raw; }

Vepo clean 2bb27f6 reported parse_error. rustc 1.93.1 accepted the identical bytes as a Rust 2021 library and emitted metadata. No code ran. With item substituted, both passed. Both also accepted &(raw), &r#raw, and &raw const raw in their tested contexts. Adding a type annotation, a space or newline after the ampersand or indexing the array did not prevent the mismatch. Both rejected an incomplete expression. The parser accepted a separate type mismatch rejected by rustc. Five cases showed the first disagreement, one the reverse. This does not classify all diagnostics in real files or authorize a global textual rewrite.

The pin uses tree-sitter-rust 0.23.3. Its [reference_expression rule](https://raw.githubusercontent.com/tree-sitter/tree-sitter-rust/v0.23.3/grammar.js) contains a raw pointer alternative. The [Rust Reference](https://doc.rust-lang.org/reference/expressions/operator-expr.html) distinguishes ordinary and raw borrows. The evidence isolates a spelling sensitivity without proving the exact internal parser decision. A useful safety rule for search is to distinguish rejecting a precisely defined parser predicate from rejecting a Rust program. A later compiler pass remains necessary for a compiler claim.

Independent Luna review supplied variable renaming, escaped keyword and explicit type controls. 12 inert cases, 12 native receipts in one stream, 12 checked reads, 12 rustc metadata checks, 20 total Vepo commands. Fresh fixture efc2be9e30be2e2e494c59821fe76284341f40f024d4e76adf684d0d7e67e4bd → 0f5d42a64ad236ca2713dfba2d95f3b1232f0a9cfcb82e9075593bbbb21c20c3. Git d6036f206787580a4b0f6d8548b43e1579589ecf, unchanged assigned Delta 0adc44d7fb38818e528c316612c9cf647efc004bff646dac6ecb9f2dc3dabbc7. No new configured check. Python 3.13.12. Inference costs unknown. Manifest SHA-256 5ff26a3fa2398220272569d217a785578138f0e9087a148bf132cbe9c1accbae.

    E="$HOME/repos/vepo-research/II - Possibility/Experiments/borrow16"
    out=$(mktemp)
    python3.13 -B "$E/probe.py" > "$out"
    python3.13 -B "$E/check.py" "$out" | diff - "$E/checked.txt"

Next investigate an endpoint-relative acceptance rule that preserves the exact native parser contract and leaves compiler validity unresolved.
