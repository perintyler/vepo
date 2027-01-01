# Derive syntax guards before caller translation

Private 2d173b7cdbd6af7aa0fa782755255e2fc821fe9054c1afb022402bcaf48a73e1. The offending files had valid chunks in an invalid order. At the top level a [Rust source file](https://doc.rust-lang.org/reference/crates-and-source-files.html) places inner attributes before items. [Inner documentation](https://doc.rust-lang.org/reference/comments.html) counts too. Extract whether each chunk has top-level file attributes or items from [Syn](https://docs.rs/syn/latest/syn/fn.parse_file.html), rejecting unsupported shebang, BOM, CR, failed parse or unguarded non-LF seam. Use AST file attributes rather than lexical search. The result synthesizes clauses automatically, including the previously observed (-2006,2005) at 16→0.

## Exact part and limits

Given stable token boundaries and a fixed classification into optional A then optional I, legal summary words form A*I*. A word fails iff some earlier I precedes a later A. For every such chunk pair j,k at a reached path forbid reach AND guard[j] AND guard[k]. Simplify constants and complementary literals. This is both necessary and sufficient for the summary test. Composition only needs to remember if I has occurred, plus absorbing failure. A function followed by //! fails even when a scan for explicit attributes would accept it, as Sol anticipated. A nested module inner doc is not a file attribute. These are grammar-level statements. No assertion of equivalence to every Syn parse or of Rust type correctness.

All 780 synthetic sequences of 1–4 chunks agreed with the native parser, including 376 rejects. All 2144 nonempty local variants in five file instances agreed, including 1032 rejects. These include the same two paths on overlapping intervals. Refused eight more file instances with 13–69 switches. Nothing inferred from exhaustive sampling there. No guards on the earliest four adjacent windows. The remainder yield 2, 1, 5, 6 respectively and the overlapping 16→0 yields 5.

For each caller theory separately unit refutation of the negated guard proves 2 of these 19 already follow, one for each interval spanning the publish.rs change. For every remaining request proof636 constructs an assignment, checks every clause, falsifies the guard and restores a mixed image rejected by Syn. There are 34 such tests total, 8 distinct failing image digests across 6 paths. This establishes lack of entailment individually. It does not establish independent necessity in the presence of other guards.

## Reconstruction

Rebuild all five affected pairs, require pre-guard formula and observation equality with windows635, check donors satisfy guards, add guards to both theories, rerun Translator. The 16→8 and 16→0 target parse failures are gone. Both selected probes now pass on each affected window. Together with the four unchanged windows in windows635 this covers 8 adjacent intervals plus a separate overlapping diagnostic. Source probes use the existing scanner and caller checks. Grounded targets also pass the Syn audit. Each new summary agrees in source and target cardinalities, shared count, maximum distance and advance count with the corresponding old summary. This comparison alone cannot prove projected equality. For 16→0 the full distance histogram and selected caller set agree with translate634, which had one hand-discovered clause and different inversion. New target 131 files, 3553221 bytes, SHA-256 fingerprint 899af2527d49a4c52628879818d18da026c42132ba896462c1575af3e8cb8c2d. The previous one was 132 files and 3556222 bytes. This is an example of implementation freedom at fixed caller behavior. Next find a universal repair preserving exact projected callers or exhibit a lost pattern.

## Replay

From the pinned Slot set E here and run bash "$E/replay.sh" /var/folders/cq/441hvfwj2c54ww_jhmhysrs40000gn/T/vepo-obligations.FZXRD4lG /var/folders/cq/441hvfwj2c54ww_jhmhysrs40000gn/T/vepo-search.WpjjlwOM with the two verified caches. First run captured with cross-checks. Inputs windows635/fixed.log SHA-256 b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f and translate634/native.log. Git pairs and file counts, with 16→0 joining last two.

```
pair 96 80 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 51 63
pair 80 64 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 63 80
pair 64 48 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 d6a66552d3a40af452bba197cec284890bd8ccb9 80 80
pair 48 32 d6a66552d3a40af452bba197cec284890bd8ccb9 1837df17cdfa2d216028bc45863d659facb10549 80 87
pair 32 24 1837df17cdfa2d216028bc45863d659facb10549 551a7f51a598cfb1e99f026dfd95590e8cd4e543 87 88
pair 24 16 551a7f51a598cfb1e99f026dfd95590e8cd4e543 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 88 94
pair 16 8 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 94 169
pair 8 0 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 d6036f206787580a4b0f6d8548b43e1579589ecf 169 195
```

Evidence f30c20fb0573d7363f456bf82d703f1b85a2ce3df5fb477ff3955db79bee1d6a.
