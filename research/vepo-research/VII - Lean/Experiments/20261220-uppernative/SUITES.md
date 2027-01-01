# Recognizing one history class with finite tests

Use the edge and ordering conventions in RANGES.md. Import SuiteMask and open Envelope, Envelope.AuditWalk and Envelope.Conformance. For example, run this in Lean with the proof dependencies built.

    #eval Conformance.inspect [(2,1),(1,0)] [(2,0),(2,1),(1,0)] [0,2]
      (readBook [(0,[(0,0)]),(2,[(0,1),(1,1),(2,0)])])

The outer none rejects inclusion or the upper audit. The result some none means the lower graph and every intermediate graph can replace the reference under the separated history contract. The example returns some (some r). Its Test contains a visible word, an old label and a total limit. Check whether this label wins at or below the limit. Here 0 still wins on [0,0,0,2] but scores two against the original limit of one. Every further edge deletion still fails the test.

The suite function takes ids and the checked upper book alone. It joins witness words for the same winner. Passing all tests characterizes the reference class among edge subsets. Each label occurs at most once. Request count does not bound word lengths, generation cost or cache size. The empty graph and the two-edge chain above can return the same bits while disagreeing on mixed words. Never use this bit vector as a complete key for arbitrary pairs.

The finiteStable and detects theorems give stable late realizations independent of permitted tie policies. They are existence proofs. The executable output here is the threshold test data. If only a fixed subset of tests is available, check that it catches at least one loss per inclusion-maximal failing subgraph. For graph-dependent availability see coverage and frontier. This is about ignoring unobserved bits. It assumes no interchangeability between an unavailable request and a successful answer.

    python3.13 -B research/lean/library.py check Envelope.Conformance.staticMask
    python3.13 -B research/lean/suite_controls.py

The disposable merge control extracts real parent links, then tests in-memory omissions, expansions and distances. It gives no guarantee about editing stored parent links, preserving real IDs across changes, Rust control flow or performance.
