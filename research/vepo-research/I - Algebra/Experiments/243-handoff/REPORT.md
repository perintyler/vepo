# A checkable two-team scheduling optimizer

Given a finite DAG and a producer ideal, add local constraints and recompile readiness. Minimize the worst number of directed approval changes with exact fresh labels and safe stale labels. Default height is the original longest chain in jobs. This preserves reachability of original requirements and bounds unit-time critical path. It can rule out original schedules. The problem supplier must ensure the DAG really permits every topological order under the intended observation.

## Use

With Python 3.13 run from research/delta-algebra. For example, put the following into workflow.json outside the checkout.

    {"jobs": 4, "producers": [0, 1], "precedence": [[0, 2], [1, 3]], "height": 4}

Run the two commands with the chosen external directory in DATA.

    python3.13 -B handoff.py "$DATA/workflow.json" > "$DATA/plan.json"
    python3.13 -B handoff.py "$DATA/workflow.json" --check "$DATA/plan.json"

Jobs have zero-based integer IDs. Edge [i,j] requires i before j. The complement of producers is the consumer team. Reverse dependencies are rejected. Omit height to use the original. The first command also checks its output. The second validates a proposed bundle against the supplied workflow and prints the compiled program. No schedule is executed by these commands. The prototype expects bounded local inputs. Large lattice searches can raise a budget exception.

* extra lists local ordering constraints. The checker rebuilds the closure and checks height.
* lower is an INEVITABLE triangular list, checked by full graph peeling. An empty list only proves zero as a lower bound.
* groups partitions the original foreign covers. Every source in each group must precede every target in the resulting order. upper equals the group count. If groups is null, the checker recomputes the TRIANGULAR price for the submitted order and uses an individual signal per distinct nonempty prerequisite row.
* Equality of lower length and upper proves global optimality. Otherwise the program gives a feasible upper bound with an open gap. Search limits do not automatically confer optimality.

The compiler combines RECTANGLE, MAXPORT and INEVITABLE. Partition search is a coloring of pairwise incompatible covers. Two assigned covers can share a bit when both off-diagonal dependencies hold. Pairwise compatibility suffices since this tests the full rectangle. Compare [Eppstein, Goodrich and Meng on biclique covers](https://ics.uci.edu/~goodrich/pubs/C-100.pdf). Here the pairs to cover are original generators while allowed cross comparisons are in a refined transitive order.

## Execution contract

Program.order and local contain predecessor masks, respectively reflexive closure and mandatory local prerequisites. signals contains one producer mask per bit. tests contains the required bit mask per job. On producer completion compute Program.label from the updated producer mask and send the whole label only on change. Start at zero, then OR incoming masks. Use Program.ready with a job, the completed mask on its own team and the received mask. Trust authenticated messages isolated to one run. A stale or duplicated message never clears a bit. Fair dispatch and eventual current delivery are needed for progress.

Fresh group labels are exact. Each target requiring a bit depends on all its sources by the checked rectangle. Conversely every original foreign cover is enforced by a bit, and all local generating edges are tested directly. On a legal prefix that enforces every predecessor. Each bit turns on at most once. The row fallback uses exactly the changing signature of TRIANGULAR.

Grouping alone is incomplete. For three producers and three consumers with every off-diagonal dependency and height two, every complete rectangle has at most two edges. Three groups are necessary, but two changes suffice. The first two producers activate one row and the last producer activates both remaining rows together. Smaller nonempty examples cannot have this gap because one side has size at most two, so two stars suffice and price one implies a rectangle.

## Checks

Run python3.13 -B -m unittest test_handoff. Across 682 bipartite matrices through three by three, all price bounds coincided. Six used signature fallback. Checked 76,620 current or stale decisions on 3,686 producer permutations. Tests include invalid edges, missing cover evidence, stale labels and a case with a genuine certificate gap.

On all 248 chronological splits of d6036f206787580a4b0f6d8548b43e1579589ecf the optimizer returned matching bounds using groups throughout. Total price 367 at original height 164, versus worst total 1,135 before local refinement. Each program's price was independently recomputed by the lattice method. Counted 519 projected search states, 67,263 shortcut tests and 1,908 grouping visits, excluding initialization, lattice and lower-witness work. At eleven sample splits replayed guarded composition with the compiled readiness tests. Cut 206 gives a 319-byte JSON plan including a newline, six added constraints and four group bits for twelve original foreign covers. These modeled workflows are alternatives on one history. The tool makes no wall-clock performance claim.

Sun Dec 20 01:57:15 UTC 2026 parent 695e37941e70fb35e4efc2f2af577a045de52f6f1fa8e8ba931ab5440228447e new 378ea0635c2d63c9ead2376b70277faa7b0c1a61a493dc353b110186b48fbd71 op 3518. Clean CLI MCP 2bb27f6. Verified 652 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 675 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol bundle_review found the minimal six-job gap. Calling the experiment copy without sibling modules failed, corrected via PYTHONPATH. Ran both CLI operations on saved revision via vepo run --no-capture. Plan and program bytes match, both exit 0 with host lock advisory. Next test alternate parent histories.

Evidence manifest SHA-256 96e844636c22b138da643927573a500b749ed702e492008fbc43bc0dd9a4ca63.
