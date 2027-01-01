# History tests without old-first tie ranks

Keep the old ID order for comparisons against the queried target. A policy may decide separately, for each request and fresh rival, whether the old target wins an equal-cost tie. A lexical order is one instance. The structural ID range identifies vertices, independently of tie priority.

- For a common policy, agreement on all permitted target bits is equivalent to equal pure winners and scores. With unit rows this is full substitution.
- For independent policies, equal observations force equal pure answers. The converse needs agreement on the tied fresh rivals. Whenever the old target wins under old-first priority, both policies must agree whether it beats every fresh rival at its cost.
- If even one old path exists, old-first and fresh-first policies disagree on some permitted query for the same history.
- Restrict to queries whose bit is independent of the fresh policy for every bounded row. These still determine all scored answers, even with arbitrary independent policies and only sufficiently late tests.

For an old word of length n and a cutoff m, duplicate the word and use the private relays with s=2m+1+2n. Each queried position has a distinct unary leaf. An old minimum d becomes 6n+2d while the fresh competitor costs 6n+2m+1. The winner at the cutoff is strict. This adapts Round 2 doubling to nonempty, incomparable appends.

The code and cache results apply to the restricted domain. Status equality includes refusal payloads. Success on sufficiently late policy-independent requests of one history suffices for the signature characterization. Cache replay preserves the selected hits and errors subject to the stated capacity and weight bounds.

    python3.13 -B research/lean/library.py check Envelope.Ballot.reuse
    python3.13 -B research/lean/ballot_controls.py

The native replay reads stored parent relations and compares all common candidates by independent breadth-first search. It does not obtain a winner bit from the Vepo CLI.
