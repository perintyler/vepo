# Local item cuts reduce peak file count from 59 to eight

Private 7901cb36f90c53497398e3d771458dbcb5a50b00742189e90d4fd4643de67893. I, Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b and d6036f206787580a4b0f6d8548b43e1579589ecf. Same independent insertion and deletion model as temporal286. Same lexical use and duplicate rules, no omissions. Only vary the treatment of 17 files with at least one parse error flag. Keep the whole-file fallback on missing terminal LF. Parser workload 201 nonempty sides, 26 flags, 1120745 nodes.

|Treatment on flagged paths|Switches|Binary clauses|Ternaries|Necessary peak|Achieved peak|Steps|Scheduling attempts|
|---|---:|---:|---:|---:|---:|---:|---:|
|Keep whole|1759|1673|257|59|59|1594|40|
|Cut after selected top-level nodes without detected errors|2182|1979|680|8|8|2094|82|
|Cut every 16 marked LF records|3784|2571|3056|10|10|3575|249|

Use the pinned [Rust grammar](https://raw.githubusercontent.com/tree-sitter/tree-sitter-rust/v0.23.3/grammar.js) and the same LF requirement at each cut. The absence of errors on a subtree does not guarantee parser correctness globally or after mixing chunks. The last control ignores syntax. Alignment differs between the two refinements, so their outcome need not track switch count. Sol notes that either refinement permits replaying each former whole-file edit as a batch of all of its switches, a valid upper bound under the stated per-step cost.

The closure287 logical lower bound matches each constructed schedule even allowing reversals. All original clauses checked on incident changes. The all-lexical eight-file batch involves three CLI tests plus core drafts/pieces.rs and project compute/key.rs, compute/spec.rs, live/queue.rs and vfs_engine/image.rs. None is a fallback file. The 59-file batch originally included 13 flagged files. The improvement is in peak width, with a long concrete route. Next minimize paths requiring repeated edits while keeping peak eight.

From Slot set E here and run bash "$E/replay.sh" passing obligations11 cache. Stage run once, wrapper syntax checked. Evidence 0bbb8385971647ac532d2e5f2b1f2977284e42092aa8f2af37cedcaa55f4ec5e.
