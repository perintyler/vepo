# All forbidden combinations of independent unit discounts

Start with a verified STABILITY region. Candidate jobs are positive-duration original edges used by no Pareto route. A permission lets that edge run one unit faster. Decide exactly which subsets preserve the frontier, and which also preserve every route realizing it. All old winners stay fixed.

## From prices to a decision diagram

A changed point must reach one of the maximal unclaimed TIEBOXES caps. To catch new ties also query the frontier caps themselves. Require an actually discounted edge on the witness path so unchanged winners never trigger alarms.

1. Give every candidate the discount. Compute the reverse path languages within these caps. Monotonicity makes this a complete screen.
2. For each nonempty root copy its accepted graph using language handles as vertices. Every retained path already satisfies the immutable pair cap. For each candidate occurrence add a parallel discounted alternative, subdividing it with a free empty job to preserve the simple graph. Tag the discount with the original job, shared by all its copies. Use DEADLINES on just work and span in this graph.
3. For each resulting language node compute a Boolean for existence without discounts and a separate monotone function for existence with at least one enabled discount. An untagged edge propagates both. A tagged edge requires its variable and either form of child acceptance. Union alternatives by OR. The resulting predicate means some affordable path exists using a nonempty subset of the allowed discounts. Other enabled discounts on that path can only lower costs. Conversely an actual escaping route uses the branch for each discounted job, so it is included. Thus the predicate also tests independent permissions over the whole zero-one box.
4. Intern reduced ordered Boolean decision nodes with largest variable first. Sort original jobs by source then destination. Original edges on every path are strictly increasing, so tagging is one node insertion. To extract minimal models as a zero-suppressed diagram, take minimal low models, plus minimal high models excluded by the low predicate with the current variable added. Monotonicity proves this recurrence. To find a largest safe permission set, take the cheapest path to false, charging one per withheld variable and enabling skipped variables.

This adapts [fault-tree minimal cut set extraction](https://altarica-association.org/members/arauzy/Publications/pdf/RauzyGauthierLeduc2007-AssessmentOfLargeFaultTreesWithBDD.pdf#page=10) to the path languages of a parametric optimizer. No polynomial bound on diagram size. Two m-job chains touching the same file have equal pair costs and span equal to work. Give the first total duration 2m−k and give each job on the second duration two. Add an empty common terminal. Exactly the k-subsets on the second chain are minimal tie violations. At m=32 and k=16 the test encoded 601,080,390 such subsets with 561 allocated nodes including intermediate results. Sol antideals279 proposed the threshold family and a blocking search. We use common-file chains to ensure serial span.

## Evidence

Run python3.13 -B -m unittest test_concessions. For 160 small DAGs all 4,093 assignments matched direct recomputation, including 940 changed frontiers and 235 changes restricted to ties. Both minimum-model families and largest safe sizes agreed with brute force.

The 264 Git input and 277 report give 288 candidates. Naive expansion and then screening only the tags both exceeded the 100k state budget. Restricting to accepted languages first solved the state problem. An omitted zero tag on a dummy edge caused a corrected KeyError. Explicit antichains exceeded two million subset comparisons, then 100k retained terms with packed comparisons. These failed versions remain in the experiment.

The final screen kept 51 relevant jobs in 41,331 states. Restricted queries added 16,422 states. The two predicates were identical, with 23 minimal conflicts, comprising five singletons, two triples, six sets of five and ten sets of seven. Including extraction used 1,638 diagram nodes. A separate hitting-set search agreed on a minimum of nine withheld jobs. Five are forced individually. The two disjoint triples require one each, and all five-subsets of another six jobs require at least two. This gives the same lower bound without search.

One optimal withholding list is (173,178), (178,179), (182,197), (217,225), (239,259), (239,262), (262,263), (263,264), (294,299). The independent low-corner checker confirmed that all remaining **279 permissions** can be exercised in any combination with unchanged winners. This saves revalidation of modeled losing alternatives. It does not accelerate the chosen routes themselves.

Next allow independent changes that actually improve winners and ask which cached evidence can be reused after their costs move.

Sun Dec 20 04:08:22 UTC 2026 parent cb042f09dc88c6a4fe323df9eeec2ba60245a586f14f49fbf3796ae0c3cdfaf4 new 0671c51685b9fbef7e49a833aa0742738d5e3f59dd9f06b77facfa956ff811fd op 3576. Clean CLI MCP 2bb27f6. Verified 760 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 774 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol antideals279 proposed exponential family and blocking. panel.py reads 264 workflow and 277 report. Preserved two state caps, dummy tag failure and two provenance caps. Next permit winner speedups.

Evidence manifest SHA-256 801c82f3a5679b55208731830896f24f3aa53d909b47d53f8f216859c2ce8e28.
