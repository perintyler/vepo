# Ordered discovery through first disagreements

19 December 2026. Verified Round 16 Computation, Bottleneck lemma and queue induction. computation.md SHA-256 4f3198a708ea654140cfadc7f2929ef50a991451c60f6c7114faa1987db65b6c, manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

## Result

A single set of best prefix and suffix witnesses for a reference trace is sufficient to recover every achievable first disagreement. This holds even with cycles if finite walks are allowed. Exact joining of segments and the spelling of each completed walk matter. A binary adaptive observer can revisit positions, ask different predicates along different branches and terminate at different depths. The resulting scheduler asks one question per distinct reachable Boolean answer log. Equal logs of this fixed observer imply equal tested predicates and terminal output.

## Kernel-checked map

Source files below use namespace Siblings. NarrowWalk gives an arbitrary edge relation, concatenation, decomposition at a minimum edge and optimum existence. Weight thresholds are natural, capped at q, the length of the reference log. None represents unreachable. The empty walk allows every threshold through q. A genuine first difference must lie strictly below q. No finite graph or simple path assumption is needed.

Divergence encodes the earliest discrepancy of an edge by recursion on the reference observation. Spells requires that all positions are emitted and all values at each position agree with the supplied input. Redundant consistent emissions are allowed. threshold shows all edge weights reach r iff the common response prefix has length at least r, for r≤q. This justifies using reference tests until the first difference. Bottleneck.first takes adjacent thresholds. Model requires every legal choice to have a spelling walk and conversely every complete walk to realize a legal choice. onePass supplies simultaneous optimum tables for every r<q. The reference itself need not be a feasible choice. BestPaths.pointer picks a single attaining walk at the highest feasible threshold for each endpoint pair. accepted proves that stitching the chosen walks through any crossing edge gives an exact witness. An unreachable endpoint has no feasibility premise to use.

LayeredWords takes vertices (number of sites consumed, bytes emitted). An arc carries its starting offset, occurrence tag and list of letters, admitted by a site-specific predicate. Choice is the subtype of paths from (0,0) to (m,n). lengths and spellsAt prove exactly m arcs, concatenated length n and exact position semantics including empty words. model needs no special casing for duplicated tags with equal bytes, length gaps or repeated tests. Occurrence identity can be retained in the tag.

BinaryPrefix.child proves that any one witness at divergence r represents exactly the entire region sharing its first r+1 answers, using prefix-freeness and binary answers. SiblingQueue.release proves the count invariant pointwise. Removing one task, reporting its witness key and adding the realizable siblings from the current depth preserves the multiplicity for every possible key. Agenda.decreases sums these counts over any covering list and proves progress. TraceVisit.scan is a Trace.Observer. once counts the actual read keys given fuel at least the size of any covering list. exactCalls equates the length with a duplicate-free list of reachable logs. book relates reads to reports.

Readout.honest verifies the witness selector using the graph, its spelling map, the ordered list of sites, predicates and answers. It ignores the attached label. OrderedAtlas.discover and Menu.allChoices instantiate this scanner with an available seed and fuel at least the syntactic leaf count, including unreachable leaves. They prove one query per reachable answer log and membership of its complete notes and terminal output in the returned report list. A stable label on each leaf can be represented by that output. labelCost instantiates the earlier replay lower bound for arbitrary independent Boolean labels that every correct algorithm must recover from local replies. A known constant label escapes this argument.

The upper theorem needs a starting choice. The empty-domain case and finding the seed are checked separately in Python. The proofs use classical selection and do not certify executable pointer tables, complexity, runtime, minimum fuel, canonical paths or the conditional hardness claim. [Perez and Régin](https://cp2016.a4cp.org/program/workshops/ws-modref-papers/Perez.pdf) use paths of multivalued decision diagrams to represent allowed tuples and study cost constraints. Here a capped minimum per path identifies all siblings of one adaptive transcript and drives an exact count of observer queries. No priority claim.

## Independent challenges and tests

Fresh Sol flagged the need to explore the whole sibling after a divergence. The reference log 0 and two leaves 10 and 11 give just one first divergence, but another query is required inside that branch. A separate Sol inspected proof types, emphasizing feasibility, noncomputability, label scope and sufficient fuel. Costs unknown.

sibling_control.py independently computes both optimum tables, reconstructs witnesses and compares the queue partition after every query against brute force. Six small menu types in all sequences through length three, every target through twice the menu count, seeds 1, 3 and 5. Of 5,133 settings, 3,075 were infeasible. The rest had 5,655 indexed feasible paths, 3,945 query calls for exactly as many reachable logs and 1,887 newly generated branches. Negative controls include ternary replies, omitted positions and constrained paths. For words restricted to 00 and 11, reading the second bit then the first against 00 makes disagreement index one impossible. Independent layers also admit 10 and incorrectly report that index unless the equality constraint is encoded. No assumption of a native ordered report API or empirical claim about Vepo.

## Replay

Slot 29, owner ~/repos/vepo, Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean CLI/MCP 2bb27f6 at launch. Guarded vfr-1219-lean op 3172 from f347ff1ac7ed67cb72237538815fe129c8c4d744a40d19c11ad77e5de17fc2f2 to d06b9131082d877e8d448c103b0743eff196c74caf8fb4438528976f820042f8. 173 paths verified by mode, bytes and full revision. Scoped cargo fmt passed with inherited host lock advisory. No Rust tests selected.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-siblings/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/sibling_control.py
    CHECK_CHANGED_FILES="$(vepo ls d06b9131082d877e8d448c103b0743eff196c74caf8fb4438528976f820042f8 research/lean)" vepo check

Lean 4.37.1 replay of 136 modules and 770 named theorems. 76 axiom-free. Overlapping counts propext 693, Quot.sound 639, Classical.choice 594. Main results use these standard axioms. Next determine the minimum batch-size cutoff for identifying occupancy profiles from Round 16 Foundations.
