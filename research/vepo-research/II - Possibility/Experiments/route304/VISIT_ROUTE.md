# Check a 21-batch migration of the Rust source projection

From a Slot with the two Git objects available run

    python3.13 -B research/possibility/visit_route.py

The checker uses Vepo to read the Rust files under crates at
6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b and
d6036f206787580a4b0f6d8548b43e1579589ecf. Files stay in memory.
Missing files and empty files coincide. No mixed code runs or gets installed.
Use trusted bounded artifacts only. Pass --plan to check another schedule
for these same endpoints.

The included visits.json has SHA-256
0a173ef1796c04e963bd770a802f55d6d9e9d863f21713880a4d4369de87342c.
It changes 151 files, revisits 13 of them and writes 165 times.
Each of the 21 atomic batches changes at most eight files.
The output includes the input checksum, 9665 eligible use records and
separate work counts for byte assembly, site discovery and rescanning.

## Reading a plan

Batch entries are zero-based indices into the sorted union of paths.
A single visit writes the complete destination. Each repeated path has
a list of pairs in fragments, keyed by its decimal index. Walk two byte
cursors from the beginning of the source and destination files. The second
number of a pair gives the length consumed. The first number is a signed
local visit number, starting at one.

* Zero consumes an identical slice on both sides and keeps it throughout.
* A negative number consumes old bytes, keeping them until the named visit.
* A positive number consumes new bytes, adding them on that visit.

Both cursors must finish exactly. Slices end at LF or end of file, with no
partial line before another slice. Every visit must actually change bytes.
The checker derives the permitted declaration signatures from both original
snapshots. It retains names with at most one declaration occurrence in each.
A literal use key includes its name, path and complete LF record. When every
endpoint containing that key has a provider, each active use must see one
declaration whose path and line occurred with that use at an endpoint.
Retained names must stay unique. No new use keys may appear.

For each matching unindented outlined module under a crate's src directory,
require exactly one nonempty target under the conventional file layout.
The platform declaration in vepo-project/src/pnpm/mod.rs has a checked
exception for its explicit linux.rs attribute. Other attributes, cfg,
inline modules and macro expansion are outside this observation.

## Scope

The plan came from a search over monotone changes to item-aligned chunks.
The search assigns chunks to visits and chooses precedence edges witnessing
the lexical and module rules. Visits in a directed cycle must be simultaneous.
A cycle group exceeding the width or containing two visits to one file rules
out every selection retaining its edges. Learning these exclusions lets the
search proceed without first guessing a batch count.

This independent checker validates the resulting byte route. It accepts
general LF slices and does not prove membership in the original item family
or optimality. Lexical matches include comments and strings. Passing says
nothing about Rust name resolution, type checking, compilation, behavior
or the availability of a multi-file atomic installation primitive.
