# Keep earlier trials and check the answer

`Envelope.KeepTrial` runs a [ranked fork plan](FORKPLAN.md) on a finite parent graph. The graph may have cycles and unrelated edges. Its visible history must be equivalent to one listed model for identification to succeed. The checker can reject an unlisted history even when the tree makes a confident guess.

```lean
import KeepCheck
open Envelope.KeepTrial
#eval identify [1,3] 5 [0,2,4,5] 2 commit [(1,4),(3,4),(4,4)] [true,true]
#eval identify [1,3] 5 [4] 0 commit [] []
```

The first call returns `some 4`. The self-loop at 4 leaves every minimum unchanged. The second returns `none`. A one-label tree stops immediately and guesses 4. The original edgeless graph belongs to class 5.

## Execution

Call `replay ids B xs e store es mask` to obtain `((guess,log),finalEdges)`. Use the domain and loss conventions of the launcher. Each pair in `es` points from child to parent. All IDs share one rank order. The helper selects a starting rank above B and every endpoint. An attempt uses at most seven rows, and advances seven ranks even on a loss.

The interpreter reads the full new packet on top of the current state for a successful observation. A true mask bit erases that observation. Then the store receives the old state, packet and optional answer and returns edges to append. Use `commit` to keep everything or `lostOnly` to keep only erased attempts. Custom stores may return partial or unrelated edges provided every returned source lies in the current seven-rank block. Targets are unrestricted. A write affecting the answer during the current attempt falls outside this model.

Use `identify` with the same arguments for a validated result. It checks the domain before replay, then compares the **original** history against the guessed model using [the finite history test](WALK_LAYERS.md). This requires direct graph access.

## Guarantees

| Lean declaration | Decision |
|---|---|
| appendLaw | Preservation of every visible walk length is equivalent to closure under one added edge after each original visible walk. |
| localized, transfer | Under the visible bound, preexisting edges from fresh sources must already be printed for exact packet matching. Matching suffices for the same bit on a history in the same class. |
| trace | Every mask produces the model label and full packet log, with unchanged exposed walk relation and readiness for the next block. |
| optimum | For a fixed initial offset and good store the worst-case number of attempts on all ready graphs equals the ranked fork budget among safe trees. |
| validate, exactClass | Every returned label is listed and valid. With a good store and at most e marked losses, each listed equivalent label is returned. |
| exclusive | At most one listed label can match. |

The trial bound counts marked losses. It excludes validation, graph inspection, allocation and storage costs. Reusing ranks can change the winner even if the old visible history stayed the same. Only the acquired parent rows of the disposable fixture come from Vepo. Packet execution and persistence are in-memory models.

```sh
python3.13 -B research/lean/keeptrial_controls.py
python3.13 -B research/lean/library.py check Envelope.KeepTrial.exactClass
```

The first command audits the proof closure and runs the controls. The second independently checks the same closure.
