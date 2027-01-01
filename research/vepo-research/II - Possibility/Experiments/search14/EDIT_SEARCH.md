# Ranking mixed source revisions

This standalone Python 3.13 experiment optimizes a line-index consistency check. It reads two pinned Vepo snapshots and reports edit masks. It never runs or saves the mixtures. From a Vepo Slot at the repository root, try

    python3.13 -B research/possibility/line_edits.py \
        551a7f51a598cfb1e99f026dfd95590e8cd4e543 \
        6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b -k 5 --locations
    python3.13 -B -m unittest discover -s research/possibility -v

Use full Git or Delta IDs present in the repository. The CLI expects trusted ordinary single-line UTF-8 paths and bounded sources. Every .rs file under crates is read at both endpoints. Acquisition errors propagate. The observer ignores metadata, absent versus empty files, and all paths outside that projection. A changed endpoint path contributes binary choices for maximal differing regions between exact LF records in Python SequenceMatcher order with autojunk enabled. Use --files for one choice per changed file. An unterminated last record cannot be followed by another selected line, since it is either a common final record or in the last differing region.

## Reading a winner

Bit i, starting at zero, chooses the new side at locations[i]. Locations give path and pairs of zero-based, half-open old and new line ranges. File order is sorted. Use --on 0x1 to require the first edit or --off 0x1 to exclude it. Scores are net changes in the number of nonblank lines by bytes.strip. Higher comes first, then smaller integer masks. Distinct assignments may yield the same bytes. In Python, compile_family(old, new) accepts two dictionaries of path to bytes. Its materialize(mask) method returns just the nonempty files.

## The observation

The byte patterns in line_edits.py identify function declarations and uses on individual lines. A declaration site also matching a use is excluded from uses. Retain names with at most one declaration per endpoint and one on at least one endpoint. A mixture may have at most one declaration per retained name. Each active use of such a name needs an active provider with a signature observed at an endpoint containing that exact use. A signature consists of path and complete declaration line. A use key consists of name, path and complete use line. A key present at an endpoint with no declaration is exempt.

Each line is constant or controlled by one literal. The two endpoints supply at most two provider sites for each retained name. Forbid simultaneous providers, and imply the disjunction of compatible providers from every guarded use. Both endpoints are feasible. After constant and tautology elimination every clause has both signs. No dependency scopes are supplied. Comments, macros, ambiguity, multi-line constructs and unrelated same-name functions can make this proxy diverge from actual Rust. Use a separate validator for syntax, builds, behavior or provenance.

## Search API and limits

From this directory import ranked and Work from closure.py. Supply a sequence of signed integer gains and a list of clauses. A literal i means bit abs(i)−1 must be selected for positive i or excluded for negative i. Each clause is a disjunction of two or three distinct variables with both signs. For example, ranked([0, -2, -1], [(-1, 2, 3)], 2, on=1) returns [(-1, 5), (-2, 3)].

For each search region enforce forced choices, units and binary implications by [maximum closure](https://hochbaum.ieor.berkeley.edu/html/pub/MS-50-anniversary-selection.pdf). Source and sink arcs encode gains and losses. Hard arcs cost more than the total absolute gain. If no hard constraint is cut, the least residual source side gives the smallest mask at maximum relaxed gain. This bounds every feasible descendant even on ties. A violated residual clause triggers a split on both values of a free bit. The heap therefore holds disjoint regions ordered by bounds. A feasible winner at the top is exact. Partition its remaining region by the first differing free bit, as in [Lawler's ranking method](https://doi.org/10.1287/mnsc.18.7.401).

Often many answers share a single minimum cut value. The optimal source sides are precisely forward-closed sets in the final residual graph containing the source and excluding the sink. Propagate inclusion forward and exclusion backward. Branch on the highest undecided bit, zero first. If the first k resulting masks all satisfy the remaining clauses, they are the exact top k. Otherwise use the heap. No false pass is inferred from a missing implication certificate.

The input cap is 10,000 edits and 100,000 rules, with k from 1 through 10. By default Work allows 5,000 subproblems and 20 million residual adjacency visits. Exhaustion raises OverflowError. An empty result means proven infeasibility. These limits do not bound alignment time, object memory, total bytes, integer widths or all instructions. General search can be exponential. Even a single required bit a with rules (−a OR u OR v) for graph edges gives minimum vertex cover when optional gains are −1.
