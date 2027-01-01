# Binary appends with incomparable parents

An ancestor can disappear when composing it with a descendant. To avoid that redundancy, give each append that enters the old interface a private unary vertex on its edge to the old graph. Even if the same old input occurs twice, these unary vertices must be private to their respective appenders. The private vertex is never a winner because the unique appender is closer from every tested position that reaches it.

Let n count occurrences and m be the desired cutoff. Start the attached construction at s=m+n. Give every queried position a separate unary leaf as before. An old total d becomes d+3n. The competing new ID costs s+2n. Thus the old winner survives exactly through the cutoff when its ID has priority on the tie.

- `RelayGraph` through `RelayClean` prove the edge transformations, rank, nonempty lists, duplicate freedom and incomparability.
- `RelaySum` through `RelayThreshold` prove the transfer of distances and threshold. `RelayLater` shows old parent pairs remain incomparable when later appends retain the old lists and separation.
- `Envelope.Routed.history` gives the equivalence to full substitution with unit rows and a common bound. Raw and maxima filters both work. General rows require visible reach in addition to the scored invariant.
- `Envelope.Routed.restrictedLaw` uses only safe queries for schedule equality. Eventual readiness for one of the compared histories suffices. Equality of codes supplies the same schedule on the other side.

The CLI control creates three disposable probes from two siblings. Each real parent list is compared as a multiset with the planned graph. The script computes distances independently from read-only database queries. Actual lexical ranks can put a fresh candidate before the old one on a tie. No assumption about hashes is built into the native check.

    python3.13 -B research/lean/library.py check Envelope.Routed.restrictedLaw
    python3.13 -B research/lean/relay_controls.py
