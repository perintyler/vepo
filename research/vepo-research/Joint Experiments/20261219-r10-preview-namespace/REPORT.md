# Go preview inherits saved-target availability before evaluating edits

The released Go preview behaved like ordinary syntax during fresh base acquisition. A held Git subtree under an unrelated overlay made the original saved target's `case.go` unavailable. Each of its three proposals retained its exact edit list and received the same directory error. The unavailable request checked zero edit lists, parsed zero times and materialized zero proposals.

The target produced through the normal rename entry point placed the unrelated overlay outside the held subtree while retaining its origin for the moved file's own acquisition. It kept `case.go` readable. All three previews returned their baseline clean, syntax-issue and clean outcomes. The source digest, path and mode in the base receipt matched the known fixture. Both targets failed with the exact missing Git object when `case.go`'s own blob was withheld. Each restored phase recovered the expected observations on both exact IDs.

| Stable phase | Original saved target | Real rename successor |
|---|---|---|
| Baseline | Three proposals checked | Three proposals checked |
| Unrelated subtree held | Unavailable before proposal work | Three proposals checked |
| Requested Git blob held | Unavailable before proposal work | Unavailable before proposal work |
| After each restoration | Original outcomes recovered | Original outcomes recovered |

The test compared complete serialized fast and ordinary preview reports per exact target and phase, then compared the base to a separate ordinary syntax request. It asserted the three expected proposal issue flags. In each healthy fast request the actual counters showed one base parse, three checked lists and two fallback calls. The ordinary preview uses three fallback calls in this fixture. The independent Luna matched the logged phases, verified the evidence checksum and checked the scoped equality and counter assertions in the saved fixture. Each proposal's exact error equals the returned base error on held-object phases. The diagnostic subtype assertions match the expected substrings.

Exact successor `d6de0d20235c897c67ddc601bc1da5d9dab92fc91582297a9b9ded3ff52ef68e` passed configured formatting, all-target Clippy and one selected Rust test, with 315 project tests filtered. Its preview implementation bytes exactly match the released `af842496d6e3f42bd5aec0c8e03f635dc67f167ee1abfcd63d221ae453d3e714` source, with saved file digest `35ea8e5fa2514ff23d4eb2625b13ac3307922f29bdcc47e91428784a1122cc77`. The changes add the fixture module and its declaration. Initial `ac15eb0718cff1de829904cd66a1aae2490c09a6bcbb849b391b7295bc879abc` stopped at the rustfmt module order check. A guarded edit corrected its test declaration. [Registered fixture](PLAN.md) · [Configured receipt](evidence/CONFIGURED-SHA256) · [First fixture gate](evidence/FORMAT-SHA256)
