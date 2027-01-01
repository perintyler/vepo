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

## Evidence and challenges

Program Algebra. Source Git d6036f206787580a4b0f6d8548b43e1579589ecf. Vepo clean 2bb27f6, Python 3.13.12. Input vfr-1219-algebra 1e0ed7a467738006cabefba57924fd6d7af1ecf3035dd394eb639f356772b89f. Result b9ef6cf7d8d498fe94fbd989735dfe4d4e57e935388a580602786e8a487c824d. All four files in research/delta-algebra verified against the saved bytes, nonexecutable. All prior 87 overlay paths unchanged. Configured check scoped to the four new paths ran formatting only. The five direct tests and the scheduled driver passed separately. CLI schedule JSON matched the working experiment byte for byte.

The general interval oracle infers birth before death, and at read j each present token requires prior birth and no earlier death. A token absent between the guard endpoints needs j before birth or death before j. The original schedule chooses the side. Any universal order compatible with that schedule must force that side. Otherwise one can place j inside the lifetime, since adding birth < j < death cannot form a cycle if neither side was forced. A self-birth is absent and a self-death present in the pre-state. External endpoints omit a bound. interval.py checked 1281 two-token traces, 23553 schedules and 38253 partial orders on one through four jobs. gaps.py checked 9604 four-version comparisons on small repeated-line strings with two contexts and two consistent token placements.

Two fresh Sol reviewers independently challenged the interval and adjacency results. One gave a bytes-only counterexample. Permanent order x(A), y′(B), x′(A), y(B) starts with x,y visible. R replaces x by x′ and S replaces y by y′. O checks only the bytes AB over the full interval. Original O,R,S succeeds. O<R and O<S are each sufficient alone. Their intersection admits R,S,O giving BA. This is the general token model with replacement actions, without the stronger named neighbor requirements of the packet engine. The second reviewer supplied the toggle argument, recurrence test and the caveat that safety must range over every linear extension of the effective order before validation. No inference costs available.

The closest references are [Papadimitriou's serializability polygraphs](https://www.cs.purdue.edu/homes/bb/cs542-20Spr/readings/cc/SCDU-Papa-79.pdf) for orientation choices and [Weidner and Kleppmann on collaborative lists](https://arxiv.org/abs/2305.00583) for named sequence ordering. The scoped result connects invisible-position constraints to live adjacent pairs for anchored replacements. It does not solve concurrent intent, distributed ordering or arbitrary observational equivalence.

| Context | Ordered pairs | Height | Width | Earlier same-path consecutive job edges now unordered |
|---|---:|---:|---:|---:|
| Whole file | 28071 | 164 | 14 | 0 |
| Required victims only | 25347 | 151 | 26 | 65 |
| One neighbor | 26675 | 157 | 20 | 46 |
| Three neighbors | 26918 | 157 | 20 | 42 |

Victims-only uses a fixed historical order even for unanchored inserts. This deliberately weaker control does not use the live engine. There were 1591 distinct Git blob reads totaling 48886358 bytes. Size thresholds kept six paths opaque, lifecycle controls seven more. No prefixes conflicted. The retained 419 paths included 246840 line tokens (8530250 bytes of line payload) over all births. At radius 3 the direct tape covered 1408845 and 1375281 token incidences for two placement rules. They produced the same reachability. A link scan before per-job deduplication read 252537 pairs. The engine read 167147 distinct job-pair incidences, installed 281244 links including initial file creation and removed 116955. These are different operation types. Alignment, packetization, storage and acquisition remain. Extra checks do not imply latency savings.

To replay the research oracles run python3.13 -B with experiment-local interval.py, trace.py, gaps.py, engine.py in turn, from the saved Slot. The saved driver command above with --schedule reproduces slot-schedule.json. No random seeds. Next determine how many link names need explicit producer attribution to validate packets whose authors lack an agreed global order.

Evidence manifest SHA-256 a65081c1efc381ace19f3f6cf5aa2415f11b2a121a06f127aa8fc4bee3f3ddfb.
