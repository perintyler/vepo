# How much ordering do named line edits really need?

A research prototype for one lifetime of a file. It takes successful atomic edits in recorded order and emits their direct prerequisites. Every topological ordering preserves the exact guards and final named sequence. This permits independent work on nearby parts of the same file.

    python3.13 -B research/delta-algebra/test_line_order.py -v
    python3.13 -B research/delta-algebra/git_line_order.py --context 3 --schedule

The second command reads the pinned Git repository and prints JSON. Its schedule names the source of each translated packet. Do not use that order for raw cherry-picks. The model does not establish that the original author, build, or review could have operated with the reduced dependencies.

## Example

From this directory in Python 3.13, create two insertions that share a retained line.

    from line_order import File, Hunk
    state = File(0, [b'a\n', b'b\n', b'c\n'])
    a, b, c = [name for name, _ in state.items()]
    x = Hunk((a, b), 1, 1, (b'x\n',))
    y = Hunk((b, c), 1, 1, (b'y\n',))
    assert state.apply(1, [x]) == {0}
    assert state.apply(2, [y]) == {0}
    assert state.read() == b'a\nx\nb\ny\nc\n'

Inside one file each token is named by its creating job and line offset within that job. START and END are permanent sentinels. A hunk checks an entire contiguous sequence of names on the pre-state and replaces the half-open slice [lo,hi). At least one neighbor remains at each end. Replacements in one job must touch disjoint links, while reads may overlap. Supply all its hunks in one call. Failed validation leaves state unchanged. One job on several files takes the union of prerequisites from each file. The low-level API makes no cross-file rollback guarantee. The driver processes private in-memory snapshots with valid packets and aborts on any mismatch.

## Why the order is exact

A link is a directed adjacent pair including boundary links. Replacing a hunk consumes its old links from the left retained neighbor through the right one and produces the new chain. A read-only hunk consumes none. Record, for each live link, the job that created this version and its readers. A reader follows the creator. A job consuming the link also follows all previous readers. Forget the old version on consumption. Include creation before all file jobs.

For sufficiency transform chronology into any linear extension by adjacent swaps of incomparable jobs. Maintain the invariant that every read sees the same producing job and every consumed version has the same preceding readers. Consider adjacent jobs A then B. A cannot consume a link read by B because that link would be absent. A cannot produce a link read by B because the producer edge orders them. B cannot consume a link read by A because that version records A as a predecessor of B. Their replacement chains therefore share at most retained endpoints and their guard chains survive either order. The two results are identical, and the invariant is preserved. This proof also covers a link that disappears and later reappears, since a read is attached to a particular version.

For necessity consider any partial order admitting the original chronology whose every linear extension is valid. Its extensions are connected by adjacent swaps of incomparable jobs. Two jobs changing the same link cannot legally interchange. A reader requiring that link also cannot cross a change of its presence. Hence each generated edge is forced. The transitive closure is the unique least such order. This concerns a single family of linear extensions. An individually valid permutation may be outside it. For example inserting then deleting a line restores an adjacency. A check of that adjacency may go before both or after both. One partial order that allows both alternatives also permits a bad check in the middle.

For a fixed global order of line identities consistent with every recorded version, the same constraints can be derived by checking absence of every historical token between the guarded names. Follow the current pair straddling any absent position. From a prior deletion to the guard, or the guard to a future birth, each change of straddling pair consumes the previous pair and creates its successor. The live dependencies propagate the required inequality. This explains why no tombstone index is needed. It assumes complete anchored hunk guards. A bytes-only comparison can hide identity changes and need not have a unique least order.

Expected work for streaming compilation is linear in presented guard length, new lines, jobs and reader memberships discharged. Storage includes live payload and links, their reader sets and seen job IDs. This excludes alignment, snapshot materialization, retained input packets and graph processing. The caller retains packets for replay. Direct edge count can grow even as fewer pairs are ordered.

## Pinned comparison

The driver uses the 249 first-parent transitions ending at d6036f206787580a4b0f6d8548b43e1579589ecf. It retains equal prefixes and suffixes and an increasing sequence of unique matching interior lines. It creates exact named guards with 1 or 3 neighboring lines on each side, including sentinels at file boundaries. It checks the chronological versions byte for byte and replays one reverse-priority topological order. It keeps whole-file precedence for excluded paths. In this history there were no distinct prefix-related paths. For another history, such paths would also need joint namespace ordering.

With context 3 the 419 eligible paths gave 1321 verified versions. Thirteen paths retained serial constraints. Across all 249 jobs, ordered pairs fell from 28071 to 26918. Height fell from 164 to 157 and maximum antichain size rose from 14 to 20. Width is computed by matching on the strict transitive closure. These quantities measure potential scheduling flexibility. They do not measure runtime or simultaneous author capacity.

Alignment and job boundaries are model choices. To preserve rejection on other input trees, keep the exact outer domain test described in GUARDS.md. The driver assumes the pinned initial state, successful immutable source reads, and the stated packet semantics. It does not change Vepo merge rules, verify source behavior or preserve arbitrary intermediate receipts under reordering.
