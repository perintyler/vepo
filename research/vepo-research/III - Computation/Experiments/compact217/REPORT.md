# Conditional projection at a trusted trace boundary

Reference Vepo be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Replay frozen split206 observations under the same scanner assumptions as join216. Each session is a fixed ordered registry, recipe and producer, with all source bytes already registered. The producer keeps the complete acquisition log. A 16-byte local session handle stands in for the established binding on each frame. It supplies no authentication against adversarial producers or channel substitution. Scope change requires reset. The three codec streams run separately under a fixed format per session.

## Sufficient data

In each successful pivot the scanner entry tag stores state and the complete relative return. Encode tags once in first occurrence order with signed varints. A call is a position difference and a tag index. Frame length, sequence, pivot, first issue and numerical monitor counters travel too. Compare all calls in order with the following subset.

1. Send the first occurrence of each (state, exact stopped slice) in the session, even at an invariant position.
2. Within each tape send one occurrence per different state, position and normalized return whose inspected interval intersects the registry variability bitmap.

Take the union. Rule 1 reconstructs the full raw leaf map by induction because the source at the pivot is shared. Rule 2 reconstructs the variable requirements, including ones reusing earlier evidence. The rest are tautological by join216. A completely empty projection still authorizes the all-rows conjunction for that pivot. Retain a separate witness per pivot. A later pivot may add evidence to earlier requirements. The two reconstructed relations therefore suffice after every arrival. This is a predicate projection on a frozen scope. It cannot stand alone as an ordered trace for audit, support arbitrary deletions or admit extra revisions without reprocessing. [VCDIFF](https://www.rfc-editor.org/rfc/rfc3284.html) encodes lossless differences via shared source and target data. Here the extra savings arise from choosing a weaker observable, with shared dictionary and generic byte compression controls.

Sol requested a splicing control. Binary templates AA and BB each supply evidence useful at a position of AB but neither complete template accepts it. Raw leaves may legitimately come from different pivots. A separate abstract scanner-query test on ab, aa, ac shows why dropping invariant evidence fails. A stationary query of the first a witnesses the second a when a later query demands the same return at offset one. This toy checks two scanner demands independently, without asserting a realizable parser execution.

## Bounded bytes

Python 3.13.12, zlib 1.2.12. Replay test.py all and controls.py all beside split206 and leaf215. All 13616 panel trials agree with full joins. Also tested singleton, truncation, wrong order, wrong handle and extra bytes. The reader trusts successful well-formed local producers. It checks framing but does not independently detect missing instrumentation. The test adapter renders retained events back to text. Decoding in this prototype copies suffixes and can take quadratic work. No timing claim.

For 64 edits, pivots 1,2,4,5, 518 events, the three transmitted streams cost the following bytes including 17 for the projection mask sent once. Full debug uses all fields from the saved row. Independent compression still uses the shared tag dictionary.

| format | raw | zlib per frame | zlib online flush | zlib offline |
|---|---:|---:|---:|---:|
| debug |33586|7182|3116|3154|
| ordered scanner |1550|737|472|425|
| projected |739|577|460|412|

Offline LZMA gives 2672, 480 and 465. The projection emits 66 variable and 40 other events. It adds 1374 bytes of slice work plus lookups and variability searches. Mask formation requires reading the registry, already done in join216. Common input, session establishment, live pin binding, producer storage and other transport are excluded. Persistent zlib recovers most of the gap. The online advantage shrinks to three bytes on the broad lookahead group. It ties on the 105-byte group (348 each) and reverses on the 62-byte group (269 versus 253) and singleton (210 versus 191, losing even without the mask). No universal compression advantage. Next revisit the minimax cost of extracting a proof under hidden additional templates.
Evidence manifest SHA-256 0fe04375f993dec2c47880772e7463270a52263198da4ccbc4b8cc6e0f1e678e.
