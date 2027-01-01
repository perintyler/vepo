# Print a target continuation for a graph packet

A `Probe` contains the original pattern, an ordered list of fresh IDs and their parent lists, and the actual query. Start with one of the [old graph packets](HISTORYARTIFACT.md). Read the schedule from start to finish, using identical additions on both sides. Compare the two results for the query.

```lean
import ProbeScore
open Envelope Envelope.HistoryProbe
#eval HistoryArtifact.plain true
#eval binary [2,9,2,3]
#eval HistoryArtifact.plain false
#eval padded [2,9,2,3]
#check score
#check reach
#check ordinaryOld
#check bridgeOld
#check rejects
```

For each mixed pattern w the following combinations are verified.

| Graph packet | Probe | Parents per fresh row | Separation |
|---|---|---|---|
| `ordinary w` or `bridge w` | `original w` | No rows | The old word changes raw winner |
| `plain false` | `padded w` | Zero | The ordered maximal list changes |
| `plain true` | `binary w` | At most two | The raw query picks ID 1 exactly before deletion |

The padded naming sends the first two distinct classes to 0 and 1. The remaining classes use isolated fresh vertices. The schedule includes an isolated vertex for each distinct class, including two unused ones.

In the binary case the detour changes the distance from 0 to 1 from three to four. Each fresh tip enters the old graph in one step. The first class goes to 0 and every other class goes to 1. The fresh competitor costs four per occurrence of the first class and one per remaining position. Before deletion the old candidate ties and wins by ID. After deletion every occurrence of the first class adds one to the old cost. The proof needs both classes. The schedule uses exactly seven auxiliary vertices plus one tip per distinct input class. No minimum fresh count is asserted.

`Replay` concerns one printed pattern and two reconstructed graph rows. It verifies the parent order, exact extension rows, legality, separation from both old histories, parent allowance, consistent injective naming and failure of the observation comparison. Packet validity and membership in the target policy are separate obligations. The controls use acquired ranks as input symbols with synthetic graphs.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryProbe.score
python3.13 -B research/lean/historyprobe_controls.py
```
