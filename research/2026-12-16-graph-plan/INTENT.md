# Can we shorten the path to a correct review?

16 December 2026 · Proposed experiment · [Design and graph measures](../../research/2026-12-16-workflow-problems/INTENT.md) · [PR evidence](../../research/2026-12-16-workflow-problems/README.md) · [Previous pilot](RESULTS.md)

Start with one concern. Compare the time and evidence needed to answer “What changed my answer since the last review?” Preserve the full diff and every edit without an assigned goal.

1. Select 12 cases before scoring. Include Core #25825 (same head, different verdict), Scout #791 (parent changed), Core #23672 (recurring symptom), clean controls, a real new regression, a mixed-purpose turn and a deliberately wrong intent link. Obtain independent labels and allow unknowns. Historical cases lack full turn attribution. Mark reconstructed links explicitly.
2. Show each case once per reviewer. Rotate between ordinary GitHub with range-diff and the same evidence grouped by request, edit and check. Keep access to the same full diff. Record conclusions before revealing the labels.
3. Count evidence records opened, active minutes, revisits to the same concern, missed defects and unsupported confidence. Compare review round trips with commit count and diff size as predictors of effort. Keep useful verification separate from unnecessary repetition.
4. Try prospective capture on one consenting multi-ticket task. Record available session and turn IDs, explicit goals, edits and split mappings locally. Measure missing and wrong links, annotation effort and whether intermediate states help beyond a Git script. Keep prompts private.

Stop if grouping hides unassigned changes, creates false reassurance or saves no meaningful review work. A small pilot can expose bad assumptions. It cannot establish a general efficiency score. No execution, publication or production change is implied by this proposal.
