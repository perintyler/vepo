# Select and answer batches of syntax queries

Run from the Vepo repository with CPython 3.13, assertions on. Input pins in query_triples.json give two local Git revisions followed by the target. All source reads use Vepo. The existing trace reader requires cc and the two pinned Cargo archives in trace_model.py. Compression requires Homebrew libzstd 1.5.7 on Apple silicon. Use only trusted local inputs.

    python3.13 -B research/possibility/query_packets.py --triple 604 --catalog
    python3.13 -B research/possibility/query_packets.py --triple 604 --names alive --records
    python3.13 -B research/possibility/query_packets.py --triple 604 --budget 1024
    python3.13 -B research/possibility/query_packets.py --triple 604 --rank 10 --curve
    python3.13 -B research/possibility/query_packets.py --all

The catalog contains target-declared spellings called from target CLI Rust files. Use names for a specified batch. Use rank for any cheapest batch of that size or budget for the largest feasible size, breaking ties by minimum cost then lowest mask in sorted spelling order, first spelling least significant. Default rank is half the catalog rounded down. The curve lists minimum bytes and distinct minimizing batch counts from size zero. The simulation verifies each selected response. Records optionally include the reconstructed per-path function byte bags in base64 and outgoing spelling labels. Empty records represent reached absences. Output JSON size is independent of the simulated protocol's accounting.

On 604 a 1024-byte budget selects 218 of 466 names using 1023 bytes. Choosing a cheap batch need not select the names a real caller needs. When given an arbitrary batch, fixing the first or second donor beforehand can waste up to 5064 or 170 bytes respectively. These are exact extrema in this model. They exclude source acquisition, parser and planning costs, network overhead and delays.

## What is preserved

Parse Rust under crates and use terminal spellings of recognized calls, resolving within declarations anywhere in the triple. Include parse recovery. Follow calls transitively with cycle detection. This models syntactic lookups only. The trace gives no guarantee of name binding, compilation, behavior or source reconstruction.

For each starting donor, compare the target against the table the receiver can derive using just the two donors. Even an unchanged caller may need its edge list patched when the target introduces a name. Propagate bitsets of requesting roots through the target graph. For every changed spelling and path record, its support is the set of roots reaching that spelling. Group identical nonempty supports and send a packet whenever the batch intersects that support. A packet deletes, copies from the other original donor, or sends literals with a choice of local Zstandard dictionaries. The patches affect disjoint keys. Every target-reached record agrees after decoding. Induction on walk length then gives identical reachable graphs. Check this by separately parsing the donors, decoding, walking and comparing to the target.

Count one method byte and three full Git IDs, two bytes for request count, a local two-byte ordinal per spelling with length-prefixed literal escapes, one starting donor byte and each complete framed packet. Assume the surrounding transport delimits request and response. The minimum empty exchange is 64 bytes. This is a concrete local codec. Other protocols can cost less.

## Exact optimization

With one start, add each positive packet charge once for hitting its support. Extra literal spelling costs use singleton supports. Split the incidence graph into connected components and convolve rank tables. In a connected component, either pay for a large support and drop its term or exclude every root in that support. An optimum of the prepaid branch that misses the support would be strictly cheaper in the exclusion branch. Thus winning branches have disjoint minimizers. Add counts on ties. For two starts, at joint minimum v the duplicates are precisely the batches attaining 2v in the sum of both bills. A third rank computation counts these. To obtain worst fixed-donor regret optimize the signed difference by branching on whether any member of an identical-incidence group is present.

General weighted minimum union is hard. Giving every vertex of a graph a query and every edge a packet shared by its endpoints, pad each vertex with private charges to equal total D. A k-set pays kD less the number of induced edges, so an exact solver can decide clique. The implementation caps catalog size, terms, states, cells and work. A limit failure returns no optimum. The solver uses no stored price answers.
