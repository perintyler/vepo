# A compiler for independently selectable optimal routes

Given a finite DAG of job alternatives and a required file union, find every nondominated work-span pair and count all routes attaining each pair. Produce a collection of subgraphs. Choose one subgraph, then follow any complete route inside it. Every choice attains an optimal pair. Every original optimal route is available somewhere. A companion checker verifies these guarantees against the workflow and gives certified lower and upper bounds on how many subgraphs are needed.

## Use

Run Python 3.13 from research/delta-algebra, with inputs and outputs outside the checkout. For example put the following in an external workflow.json.

    {"jobs":[[[-1,2,["x"]]], [[-1,1,["y"]]], [[0,1,["y"]],[1,2,["x"]]]],"target":["x","y"]}

Each row lists incoming jobs at the zero-based vertex for that row. Each job has a parent index (−1 is the virtual source), a nonnegative integer duration and a list of distinct file names. Parents must be earlier and unique within each row. The last vertex is the sink. Duration is also charged as work. Span is the largest total duration along a chain of earlier-to-later overlaps. Require the exact union of touched file names in target. Jobs with empty footprints still take time.

    python3.13 -B portfolio.py "$DATA/workflow.json" > "$DATA/program.json"
    python3.13 -B portfolio.py "$DATA/workflow.json" --check "$DATA/program.json"
    python3.13 -B portfolio.py "$DATA/workflow.json" --check "$DATA/program.json" --select 0 0

The compiler outputs frontier triples (work, span, number of routes), modes as lists of allowed edges, and packing as lists of original route vertices witnessing the lower bound. A route omits the virtual source. Selection uses zero-based mode and rank in lexicographic vertex order within the mode, rechecks the proof and recomputes the chosen route's costs and support. The same route may be available under multiple modes. The command plans jobs only.

## Proof boundary

The optimizer uses extended SYNCLABEL encodings with PATHTRACE. The checker derives its own language using original masks and DEADLINES, checking each corner and excluding all adjacent improvement rectangles. It never runs the timing optimizer or trusts its labels. REMAP enforces support via a deterministic product. Remove the terminal job and project back to original edge names **before** determinizing via SPLICING. This matters because a mode authorizes local edges independent of the prefix's hidden coverage state. Minimized acyclic states use the [right-language principle](https://aclanthology.org/J00-1002/).

Check each mode by counting all paths against accepted ones restricted to that mode. For coverage, traverse the accepted automaton carrying a bit set of modes still containing every edge read, initially all of them. An empty set anywhere in this trimmed graph proves a missed route. Sol program264_review gave the regression where overlapping modes count one route twice and miss another despite matching the total. Each proposed packing route must itself be optimal. Pairwise unsafe unions give a clique lower bound by MODES. The checker reports global optimality only when that lower bound meets the number of verified modes.

This prototype accepts bounded local instances. It rejects infeasible inputs and raises on resource limits. It groups whole cost families when safe and falls back to individual paths for small nonclosed families. The partition solver allows up to sixteen bundles. Its packing is a sample, so an open gap is possible. The checker verifies arbitrary coverage by the submitted modes within its own state limits. Syntax uses ordinary Python JSON decoding. The graph supplier must justify the observation model. For ANCESTRAL this requires exact guarded differences from empty, common final snapshot and global prefix incomparability of names. Supplying file names and durations alone cannot prove these conditions for arbitrary software, nor preserve intermediate audit observations.

## Evidence

Run python3.13 -B -m unittest test_portfolio. On 1,472 tiny inputs, direct enumeration confirmed all costs, counts and allowed path sets on 878 feasible inputs including 30 with ties. The compiler rejected all 594 infeasible inputs. Tests include the double-counting attack, leaks after dropping coverage state, false costs, duplicate parents, incompatible proof claims and out-of-range selection.

On the workflow extracted from d6036f206787580a4b0f6d8548b43e1579589ecf, the compiler operates without supplied optima. The checker returned 21,384 optimal routes, lower and upper bounds four, across eleven Pareto values. The modes contained 10,800, 72, 3,600 and 6,912 routes. The program occupied 11,238 bytes versus 201,813 for the workflow. These objects serve different purposes and both are needed for verification. Both endpoints of each rank interval replayed with the advertised cost pairs and full support.

Next test whether teams with separately certified objectives can synthesize common modes without exposing every local alternative to a central optimizer.

Sun Dec 20 03:09:46 UTC 2026 parent 9180a1e4871feabe7e1237c9889bb15ad290a7872b9006cc8a4f88aa6dc26019 new 3f306248cd831bc709cf4b9b3b86b90ae748f9a4d3dfc21d2cbb26392356b971 op 3552. Clean CLI MCP 2bb27f6. Verified 715 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 743 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol program264_review supplied the overlapping cover adversary. extract.py plus source.py extracts workflow.json at the pinned Git control. vepo run --no-capture at the new immutable ID executed all three PORTFOLIO commands (selection mode 0 rank 10799) from the Slot with DATA pointing here. All three exited zero and lifted zero with the known Cargo.lock advisory. Program byte-identical, checker returned 4 / 4 and selected 190 jobs with work 5758 span 4792. Post-run sync confirmed same ID and lifted zero. Next test independent local compilation on factorized Git intervals.

Evidence manifest SHA-256 28f7fd40ccdce975d023c01f27f016f57639ce9db89f1865a6cda443773934e8.
