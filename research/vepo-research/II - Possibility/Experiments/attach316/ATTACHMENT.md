# Check path attachment through a Rust migration

Run from the Slot with the pinned Vepo objects available.

    python3.13 -B research/possibility/attachment_check.py

This reads the same two immutable source projections as VISIT_ROUTE.md,
reconstructs every changed buffer and checks explicit paths from attached files.
No intermediate code is installed, compiled or executed. Use trusted, bounded
artifacts only. The default attached.json has SHA-256
3b8dd8b21d8787842e93e620044fdd679aa7809fe428d83545f1f01354e10624.

| Observation | Value |
| --- | ---: |
| Changed paths | 151 |
| Peak files per batch | 8 |
| Revisited files | 15 |
| Total file writes | 167 |
| Batches | 21 |
| Peak full-buffer bytes | 437,037 |
| Total full-buffer bytes | 5,030,824 |
| Eligible call records | 9,665 |
| Explicit module prefix records | 598 |

Payload counts complete post-write buffers. Physical storage, caching and
deduplication can give different costs.

For a negative control, run

    python3.13 -B research/possibility/attachment_check.py --plan research/possibility/visits.json

The earlier plan satisfies the call and module file checks. At batch three,
a reachable vepo-mcp file refers to vepo_project::execution while the target
is detached. This observation includes documentation as well as code.

## Observation

Follow outlined modules from conventional lib.rs and main.rs roots under
crates/*/src using visit_route.targets. Both endpoints must attach all their
source files, with a consistent one-to-one mapping between files and logical
module names. Scan raw LF records for contiguous ASCII paths anchored by
crate:: or vepo_name::. Use the crate directory with hyphens changed to
underscores as its external name. Take the longest known outlined module
prefix whose last segment is followed by a double colon. A key consists of
source file, full record, logical prefix, local flag and import flag.

At each boundary the keys in attached files must be among the endpoint
keys, and each referenced prefix must be attached under its original name.
A detached caller carries no such demand. Existence of the target file
alone is insufficient. File counts per boundary appear in attachments.

This is a lexical convention inspired by
[Rust paths](https://doc.rust-lang.org/reference/paths.html).
It includes comments and misses paths split by spaces or newlines. It
does not handle renaming, imports through aliases, inline replacements,
macros, cfg or actual Rust binding.

## Search context

The search used a forest of potential module edges. For each source path,
select one active declaration per edge. Each conjunction of such choices
and a live use implies the declaration disjunction for each target edge.
Expansion depends on the product of alternative counts along a source
path. Only one edge had two enabling guards in this pair.

To minimize peak bytes the search separated two large final visits by
requiring a Boolean assignment satisfying their precedence graph with
opposite values at those visits. It then scheduled a six-file group with
the smallest compatible partner. Capacity eight across 21 batches leaves
only one spare slot among 167 writes, so the six-file group needs at least
one partner. The selected extra file is a 673-byte test helper.

This command checks feasibility and payload. It does not independently
reconstruct the search's allowed chunk boundaries or certify optimality.
