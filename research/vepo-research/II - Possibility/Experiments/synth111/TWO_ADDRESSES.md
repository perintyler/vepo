# Two addresses for every lookup in a source

Choose one of two saved versions independently at each changing Rust file under crates. We want the smallest set of source masks that covers every possible transitive function lookup. For each source we also want as few masks as possible to serve all its lookups. See [the observer and file numbering](DICTIONARIES.md) for the exact model. A match means equal spelling traces including per-file function bytes, multiplicity and observed absence. Parser recovery and spelling collisions are included. No selected code runs. These results say nothing about binding, buildability or execution.

The synthesizer takes a guarded lookup graph extracted from the two endpoints. It derives representative values and routing rules without being given filling coefficients, switch choices or target counts. For the built-in pairs it reads just the endpoint IDs from dictionaries.json. The older [address index](NAVIGATION.md) uses different representatives for these same main labels. Keep the dictionary construction and pair identity in any cache key.

|Pair|Bits|Minimum entries|Earlier router's worst count|Synthesized worst count|
|---|---:|---:|---:|---:|
|402|46|377957122048|7|2|
|513|56|318583494148096|10|2|
|604|80|78446527034305353351168|12|2|
|615|73|815715053746721390592|10|2|

On pair 021 the search returns no plan. The separate lower bound in DICTIONARIES.md proves that one entry per main trace is insufficient there. In general an unsuccessful search is inconclusive.

## Replay and query

From the repository root use Python 3.13 with assertions enabled and the trusted, cached parser dependencies described in REUSE.md. Each command builds its own index. Use PairIndex in a long-lived Python process to amortize compilation. Only use bounded, trusted inputs.

    script=research/possibility/pair_synthesis.py
    set -o pipefail
    python3.13 -B "$script" --all | diff - research/possibility/synthesis_counts.json
    python3.13 -B "$script" --pair 604 --source 0x5
    python3.13 -B "$script" --pair 604 --source 0x5 --root main
    python3.13 -B "$script" --refs "$old_full_id" "$new_full_id" --source 0
    python3.13 -B -m unittest discover -s research/possibility

File i uses bit i−1. A set bit selects the second endpoint. To see file numbering for a built-in pair use route_dictionary.py with the pair and --paths. The query returns addresses and the corresponding source masks. Each address is the zero-based lexicographic rank of the associated main trace's zero-filled label. Without a root filter the counts say how many starting spellings use each address.

## How the synthesis works

Compile primary read predicates for main and exception predicates for all roots. A root has an exception at a file exactly when that root reads the file and main does not. Each main trace needs its own representative. Retain all the digits that trace reads. The problem is how to fill the rest. To route a root, use the main representative unless its fill disagrees with some exception of that root.

1. Select donor candidates among files always read by main. Exclude any file reachable from any possibly exceptional root, even with guards ignored. Adjusting these candidates preserves every potentially missed trace.
2. Try no switch and each candidate as a switch forced to one. Verify by diagram restriction that no main read disappears. Exclude the switch and any digit affecting the new read predicates from the available donors. This step allows a donor to influence main before switching.
3. For each remaining exception at digit b, check whether the same root could have had a different original exception at the same source. If that happens, sharing is allowed only when the original switch was zero and the desired bit b was one. Without a switch, any such pairing disallows sharing. These are exact diagram implications. Files failing this test get individual donors. All other remaining exceptions can use one shared donor.
4. Keep feasible plans and minimize the number of donors within this family, breaking ties by switch number. Fill unread individual digits from their respective donors. Fill unread shared digits with the shared donor if switched on or if there is no switch. Otherwise fill them with zero. All unassigned unread digits default to zero.
5. For the second address, set the switch, set individual donors to their desired outputs, and set the shared donor to one if switching from zero. Otherwise flip the shared donor. Take the main representative of this adjusted source.

## Why two suffice

Consider any root missed by the first address. It reads none of the changed donors or switch. By replay its adaptive trace stays fixed as they change. The second representative retains every digit of that trace now read by main, including newly read digits. Individual donors supply their requested answers.

If the switch was zero, any still-needed shared digit that occurred alongside another original exception has desired value one by the pairing check. If there was no other exception, the first address failed on that digit alone. Its fill was zero, so again one is required. Setting the donor supplies both cases. With the switch already one or absent, a remaining shared digit was necessarily the only exception for that root. Flipping the donor supplies exactly the missing value. Thus the second address serves all missed roots simultaneously.

This proves the lower bound from main is attained. A single common address across all roots would require an entry for every assignment to the union of the local read masks, because every spelling is itself a root. For the four rows in the table this exceeds the minimum. Two therefore optimize the worst case among all minimum dictionaries.

The reported work includes graph discovery, synthesis and direct checks of every root at both endpoints on successful pairs. Diagram sizes and the number of stored lookups can still grow rapidly on other families. Dictionary sizes describe virtual sets. The address counts measure how many entries serve a query, with no assumption that the entries have been materialized or that a compiler can reuse them.
