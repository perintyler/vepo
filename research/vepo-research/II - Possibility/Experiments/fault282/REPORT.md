# Six omitted observations give 140 minimal loss conditions

Private 7901cb36f90c53497398e3d771458dbcb5a50b00742189e90d4fd4643de67893. Same I graph, exact Git controls, 9665 optional use keys and 986 live records as hub280 and cuts281. At root 141 compute which files leave its SCC for any omission set of size at most p.

|p|Vulnerable files|Distinct minimal conditions|Total incidences|Records appearing|Upper bound on files lost|
|---:|---:|---:|---:|---:|---:|
|3|38|46|68|79|8|
|6|64|140|419|243|60|
|10|stopped| | | | |

Initialize failure to true for every file except the root. For each nonroot conjoin across incoming edges the disjunction of predecessor failure and deletion of the complete record bundle on that edge. Protected edges from cuts281 have deletion false. Iterate to stability in sorted in-place sweeps in both directions. For every omission mask synchronous iteration after j rounds marks exactly vertices unreachable by j steps, and each in-place sweep progresses at least as far without dropping true unreachable vertices. Thus at most n sweeps including stability. Sol warns that the wrong initial state permits cyclic self-support. OR both directional failures for each file.

Following the [minimal cut set approach](https://www.sciencedirect.com/science/article/pii/095183209290152B), store inclusion minima, AND by pairwise unions and OR by merging. Omit terms larger than p as subsequent unions cannot shrink them. This handles cyclic reach and whole edge bundles. For a file credit each record the largest reciprocal size of a minimal condition containing it. If a file is lost the omitted records earn at least one unit for that file. Sum credits per record then take the top p and round down. At three omissions a strict majority remains at root, so its size is the largest. At six this bound is inconclusive.

Two hundred tiny systems checked against explicit SCCs across all allowed masks, including overlapping deletions. The three-record run took 592 union charges and the six-record run 81736 after shared capped flow. Ten hit a 400000 single-product guard before construction. No conclusion for ten. Next aggregate the exact distribution and prove majority without enumerating omissions.

From Slot set E here and run bash "$E/replay.sh" with no arguments. Stages run separately, wrapper syntax checked. Evidence 6831a1c7d6bda15638279387bfc0d8440dea342067211947722ebe690e13e56a.
