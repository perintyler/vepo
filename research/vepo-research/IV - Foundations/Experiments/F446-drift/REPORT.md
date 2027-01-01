# What survives a later revision?

Saved 00b75af7cd6dc83498b1a1bf58e5bf67cbe6390648ebd51aedd1d76d65b03c09, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence c8f62ef0caf29e0150a86a3f5519549bfb95f0c86f39fa927a3b1289e133dd9a. Extend F435's eight triples with F440 and F444. Use only those ten additions to build F445's full planner at width 30. Then replay F445's changes to two paths of F444. Forty-two new immutable Vepo reads check current digests on 30 paths and the two later triples at their parent and successor IDs. Combined with F421 and F435 this gives 129 observations. The revision chain and status changes of these paths are checked offline. This is a within-program trace, with the last event excluded from layout construction but already known to the investigator.

## Replay

All eleven events have disjoint group and parity addresses within each event. A subset of a previously admitted triple necessarily does. Repeated changes on already changed paths leave the F420 index unchanged until they revert to baseline. In the final single-event window those two paths start at their F444 bytes, so both statuses change. Exact recovery held for all 66 windows on each of 19 orders. Every window pays 30 first reads and 65 windows pay 28 second reads. The final pair alone pays either 19 or 20 depending on adjacency. All three named orders gave 19.

Chronological and artifact-role orders sent 27 primary and two repair probes with no preference loss. Lexical order sent 27 primary, three tie-breaks and one repair. Of 256 seed-446 permutations, 255 needed no repair and one needed one. The printed seeded recovery count refers to numbers of extra placement probes. Fewer repairs alone gives no guarantee of fewer total questions.

## Exact drift controls

Each site occupies an edge of the group-to-parity graph. A simultaneous write set is a matching, so the [matching polynomial](https://eac.cs.tu-dortmund.de/storages/eac-cs/r/summerschool-2022/Regts-Patel_Part-1.pdf) counts the available sets by size. Of 435 pairs, 3D²−2=298 are safe. Of 4060 triples, D³−2D=980 are safe. The two parity obstacles cannot both occur inside a rainbow triple because they require different members of the middle lane.

Sol drift446's replacement control keeps two sites from a uniformly selected original triple, omits a uniform member, and draws a uniform outsider. Only nine outsiders are in the missing lane. Each parity obstacle removes two trials according to which endpoint was retained. Thus 266/810 are safe, independent of the layout within this family. Exhaustive counts agreed. This isolates a sharp reduction in admission from mixing sites even though the full capacity and read cost are unchanged.

Python3.13.12 -B -P offline.py reproduces first.txt with saved research/foundations on PYTHONPATH and F421-revisions and F435-replay manifests. 928030 units with replay. Inference unknown. Next derive the general tradeoff between read savings and the number of admissible future writes for a fixed overlap graph.
