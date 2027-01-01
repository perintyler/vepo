2026-12-19T15:14:24Z

# Independent paper challenge for names86

Paper-only review of the charter, names86 plan, and actions85 and saved69 reports. Tests, builds, probes, and Vepo invocations performed for this review each total zero. Inference cost unknown.

## Byte discovery may merge distinct parser inputs

Freeze the byte predicate and boundary rule before counting hits. In particular, specify whether digits and underscore belong to a maximal word, whether adjacent non-ASCII bytes reject the request, and whether the range is tested on the entire run. Test lengths 1, 2, 63, and 64. A 64-byte run must never qualify by truncation or by matching a suffix. Include an identifier with an internal q or f preceded by a letter, digit, or underscore and a keyword-prefix identifier sharing a prefix with an explicitly excluded literal. Exclusion needs whole-word equality. A keyword and a same-initial identifier must never share an admissible key if their lexer actions differ.

Treat raw discovery as an overapproximation. A candidate-looking run inside a comment or literal may affect lexical semantics or recovery. Try changing only such a run in a target with an otherwise warm positive key. Demand either preservation of those bytes in the key, refusal, or evidence that the online certificate covers those bytes. A fresh agreeing parse on the original anchor alone does not establish coverage. Keep key fields unambiguous and ordered, and retain byte-exact untouched spans. Challenge independently placed and repeated renames with a pair that changes equality relationships among candidate runs. Projection must either use per-occurrence edits without assuming shared spellings or encode and enforce any equality constraints it needs. Mixed widths should exercise shifted diagnostics, including multiple earlier edits on one line and edits on prior lines.

## Negative routing is an optimization of dispatch

A cached refusal can skip a new probe and route newly acquired bytes to native fresh verification. It cannot supply a syntax verdict, turn an unavailable read into a hit, or authorize use of earlier successful bytes. In the counts, identify negatives that are certificate refusals separately from acquisition, tool identity, witness, and recipe failures. A transient read failure followed by restoration at the same full ID must not poison otherwise admissible requests. Repeat an unsupported key with changed candidate spellings and widths and compare each native verdict, rather than inferring that the anchor's native verdict applies. The refusal cache can conservatively over-route without a correctness failure, but record those extra native calls when evaluating savings. When challenging substitutions of recipe metadata, distinguish refusal under the pinned oracle from any claim about executing another parser.

## Saved verdicts need independent acquisition and parsing

For the positive path, use a fresh native comparator that independently resolves and reads each requested saved pin and path, and parses the resulting bytes without the adapter's acquired-byte buffer, witness lookup, key, admission decision, or projection. Sharing a fixed parser specification and fixture setup is compatible with this test. Sharing the adapter's acquisition output would hide a wrong-target acquisition failure. Compare occurrence order, exact IDs within each pass, availability status, and all report fields before any cross-pass ID normalization. The native work required for adapter fallback and the independent comparison calls should appear separately in the ledger.

Warm an admitted key before removing a saved blob. Bracket the unavailable request with neighboring warm hits and reproduce a pre-fault verdict after restoration. Collect independent native evidence within the same quiescent fault window, and retain failed acquisition separately from any subsequent fallback outcome. Otherwise comparison can accidentally use an available blob after restoration or give the comparator the adapter's failure as input. This tests the per-occurrence availability distinction in saved69.

## Decision threshold

Define the at-least-24 body cohort up front using distinct byte bodies, present the bound of two probes with its denominator, and report probe counts for controls and the complete schedule independently. Show how many native calls the adapter paid on clean bodies and how many warm hits used projection. Zero probes from unconditional native routing could satisfy the probe bound alone. The actions85 evidence supports a guarded finite claim. The saved experiment can extend it only for the actual corpus, pinned tools, and acquisition conditions exercised.
