# A blind local choice experiment on optimal histories

Given a verified PORTFOLIO signal, discard edges outside complete routes. For each vertex multiply the number of prefixes by the number of suffixes. Equality with the total marks exactly the mandatory vertices. This is [path counting](https://cs.nyu.edu/~mohri/pub/jalc.pdf) in a graph already certified to be closed under all splices. Cut there and bucket edges by interval. The ratio of successive prefix counts is the local choice count. Total path count is their product. No selected local path can affect admissibility in another interval.

An author can optimize any function of its own interval. Since every combination is admitted, taking one local minimizer per interval attains all these local minima simultaneously. Concatenation only needs to verify endpoints and edge membership. This does not ensure a particular global work or span value, only membership in the certified Pareto family. The implementation fills unassigned intervals with their lexicographically first path.

## Independent trial

Use mode zero of the frozen program in 264-portfolio. Of 177 intervals seven have multiple choices, with sizes 2,25,3,2,6,2,3. Two independent Sol authors received only local edge data and a local criterion. Neither saw the other input, the saved program or the control outcomes. They returned code as text. The coordinator reviewed it and ran it locally. The other intervals were fixed lexicographically.

* burst265 got 22 edges from 158 to 173 with work only. Minimize largest job then sum of squares then vertex word. Two backwards passes took 44 edge examinations excluding setup. Independent enumeration of all 25 paths confirmed the predicted route, bottleneck 22 and sum of squares 861. The lexicographic control already attained this answer.
* churn265 got 35 edges from 239 to 281 with anonymous file identities only. Minimize largest file touch count then total touches then vertex word. Prefix enumeration took 64 outgoing edge examinations. Independent enumeration of the six alternatives confirmed the route. Maximum touches fell from six to five and total touches from 106 to **74**. The author's estimate of 73 was off by one. Its code selected the correct tuple.

The two serialized local inputs were 277 and 1,095 bytes, excluding task descriptions. Their selectors ran independently, with no cross-author messages or revision loop. For a Cartesian enumeration control, 25+6 local scores replace 150 joint path combinations. The actual selectors used different algorithms. This trial includes prior central compilation and independent oracle validation and does not establish lower end-to-end cost.

The assembled route changed from 212 to 198 jobs. Real index operations fell from 5,830 to 5,766 and weighted span rose from 4,744 to 4,785. Both are optimal tradeoffs. Both passed serial replay with identical required union, composed guard plan and final tree. The coordination guarantee is conditional on choosing the same mode, DAG and cut identifiers.

## Limits and tests

Sol local265_review supplied a counterexample for route-wide maximum touches. In each of three intervals choose one touch on a common file or two on an interval-private file. Independent local peak minimizers all use the common file, with global peak three. Switching one interval attains two. No plan attains one.

Run python3.13 -B -m unittest test_localchoice. Of 1,099 topological subgraphs up to four vertices after origin, 895 admitted complete paths, including the empty instance. All mandatory cuts, products and assembled paths agreed with 1,808 literal routes. The Git panel uses d6036f206787580a4b0f6d8548b43e1579589ecf and the prior 264 workflow and certificate. Rerun window.py to regenerate the authors' inputs in a copy of the experiment folder, then panel.py to validate and replay.

Next price route-wide repeated-file interactions and ask which intervals still admit independent optimization once the local objectives are coupled.

Sun Dec 20 03:13:59 UTC 2026 parent 3f306248cd831bc709cf4b9b3b86b90ae748f9a4d3dfc21d2cbb26392356b971 new 40ae9a40f080c408690c94984576a5c44360c672f030b93bf6516f7f83812922 op 3554. Clean CLI MCP 2bb27f6. Verified 718 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 745 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol burst265 and churn265 independently authored local selectors, Sol local265_review supplied the global-peak counterexample. panel.py uses frozen 264 input and program and pinned Git control. Secondary total corrected from 73 to 74. Next classify quadratic coupling.

Evidence manifest SHA-256 e9786a3794264d133480c530aa13b231d74a94a273ebf86dd750974b17fb6729.
