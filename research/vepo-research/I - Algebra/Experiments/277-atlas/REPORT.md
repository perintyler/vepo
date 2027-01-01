# Verified choices for an exact-target workflow

From the Delta use the following commands with a workflow in PORTFOLIO format.

```sh
python3.13 -B research/delta-algebra/atlas.py workflow.json > report.json
python3.13 -B research/delta-algebra/atlas.py workflow.json --check report.json
python3.13 -B research/delta-algebra/atlas.py workflow.json --check report.json --choose 7 1 2 1 1
```

The selection example is specific to the Git 264 input. The first integer selects a frontier row from zero. Each remaining integer chooses a route within one variable interval, from zero to one less than its size. The output is a sequence of original vertex numbers, omitting source −1. Rank order is induced by the minimized reverse language. The report is tied to the input for interpretation, and checking it recomputes the languages.

## Input and objective

The JSON object contains target, a list of required file names, and jobs, a list of incoming edge lists for consecutive zero-based vertices. Each incoming edge is [parent,work,files] with smaller parent or −1, nonnegative integer work and a list of touched names. No repeated parent or name within a list. A route from −1 to the last vertex must touch exactly the target union. An empty workflow admits the empty route only for an empty target. No feasible routes gives an empty report.

Minimize the three TRIPLES costs jointly. Work adds. A job ends after its duration plus the maximum prior finish on a shared file, with default zero. Span is the largest end. The last objective counts pairs of touches per file, summed across files. The caller must justify substitutability of the routes. This tool does not infer semantics from file names, edit software, or preserve intermediate history. The 264 Git input uses the ANCESTRAL final-tree and guard observer.

## Guarantees

REMAP tracks outstanding target files after excluding files inevitable on every suffix. This is a deterministic lift, and only complete routes survive trimming. Replace the synthetic terminal mask by zero. One zero-duration empty edge preserves all three metrics and gives one extension of each feasible route.

Discover work and span seeds by OFFSETS and DEADLINES, add a witness from CHARGES and search all tradeoffs with TRIPLES. The checker skips all discovery and uses TIEBOXES to verify a sorted incomparable frontier with realized points and no unclaimed feasible region. It reconstructs every tied route as a language, factors at mandatory lifted vertices with one reverse state and checks the entire report including multiplicities and interval sizes. This shares graph parsing and lifting with discovery. It is an independent cost check conditional on that model.

A unique reverse state makes all prefix languages at a cut identical across suffixes by the [right-language criterion for acyclic automata](https://aclanthology.org/J00-1002.pdf#page=2). Recombine arbitrary rank choices within that row. Projection preserves the result because the complete lifted path is chosen first. A mandatory original join alone is unsafe. In Sol planner277's example two diamonds each choose a or b with target both. Only the two crossed paths pass. The selector exposes one two-choice interval instead of two independent bits.

## Checks and limits

Run python3.13 -B -m unittest test_atlas. Among 160 seeded small workflows with 3,522 original paths, 130 were feasible. All 186 frontier points, counts and 189 independently selected paths matched direct enumeration. On the raw 264 workflow the tool discovered all 13 triples and selected 19,620 distinct routes with three to eight independent variable intervals per triple. The 1,664-byte JSON report includes the final newline. Removing a point, improving a claimed cost, inflating a count or dropping an interval all failed verification.

For row seven, work 5,790, span 4,772 and 16,296 repeated-file pairs, the four intervals have 2,3,2,2 options for 24 combinations. This is a conditional independence guarantee after the team agrees on the workflow and one tradeoff. Verification still requires the workflow and bounded computation. The methods may be exponential. Reaching a module cap is inconclusive and distinct from an empty result. Python's ordinary JSON parser is used on local research inputs.

Next investigate whether a verified solution can survive future changes to jobs without repeating global checks.

Sun Dec 20 03:57:43 UTC 2026 parent a3381058b3aba2030a63cf8719933fe87fb1eac97f08b124c7c64d6933c3e5eb new 5a7968155e1c9fea82aa4f4d977681493b1159f54080a9ce93707b8f26f628ae op 3573. Clean CLI MCP 2bb27f6. Verified 754 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 770 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol planner277 supplied crossed support test. panel.py reads 264 workflow only. CLI evidence via cli.sh on immutable ID reads same workflow and rejects broken.json. Reproduce into a new folder with same relative input, preserve frozen files. Three successful vepo run --no-capture commands and one expected verification rejection exit 2, all lifted zero. Post-sync same ID lifted zero. Report byte-identical. selected.py recomputed 194 jobs work 5790 span 4772 pairs 16296. Review 188693 CLI reads with one read/not_found at snapshot. Existing volume note stands. Next verify independent duration revisions.

Evidence manifest SHA-256 72529a12d064a27b88d4f4d91b652e1f8fa803cd77e771fefcfae25f4d797c08.
