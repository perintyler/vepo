# A and D still split after the visibility filter

Private 73f234bdf9d61ac24e499df73b5316f19b879db230c1df6f64981526923d7740. A,B,C from transfer263 and D from donors243. Git IDs in transfer139, midpoint174 and history118 sources.json, ordered earliest to latest using midpoint174/history.txt. Base d6036f206787580a4b0f6d8548b43e1579589ecf. Same domains and key masks as syntax267. Prediction partially failed.

|Library|Disjoint paths at cuts 0,1,2,3,4|Largest direct donor batch at those cuts|Donor pairs with a direct cycle at cut 3|
|---|---|---|---|
|A|5,4,4,3,0|9,8,8,6,1|16 of 45|
|B|5,4,4,0,0|12,11,11,6,1|8 of 15|
|C|3,2,2,0,0|14,14,14,6,1|46 of 120|
|D|5,4,4,3,0|16,16,16,9,1|29 of 66|

Cut zero keeps any syntax-supported call key. One requires field-only keys to have a co-observed declaration with a parsed self_parameter. Two also matches named non-extra argument counts excluding that receiver. Three additionally requires matching second path components or a function item beginning pub followed by whitespace. Four drops all field-only keys. One witness saves a whole spelling, path, LF-record key across all snapshots. The lexical co-occurrence and duplicate rules remain unchanged. All cuts only remove constraints. Counts increased monotonically, e.g. D from 38953674561916436745093120 to 345105012352237903577088000 at cut three. All map counts and donor batch histograms are in main.log. All split domains had two pieces folded to points using reach246, otherwise one piece folded to a point. Separation counts disjoint paths after filtering and lower bounds simultaneous writes. The SCC direct bound from once248 concerns write-once schedules and each constructed schedule was checked at batch boundaries.

The added [grammar](https://raw.githubusercontent.com/tree-sitter/tree-sitter-rust/v0.23.3/grammar.js) measurements use the same 2374126 node visits including the new assertion fixture, 91 flags, 109 misses and 60 outside. No inference of [Rust dispatch](https://doc.rust-lang.org/reference/expressions/method-call-expr.html) or [accessibility](https://doc.rust-lang.org/reference/visibility-and-privacy.html). Typed self, exports, macros and conditional compilation all raise issues. Sol observes that the wrong type in one crate may still qualify, while valid external trait method calls can be lost. None of the 81 D field-only map_err keys survives cut one. Fifteen insert keys and eleven symlink_target keys survive cut three. The residual three disjoint paths are direct lib.rs, query_plan.rs and vsym2.rs in both A and D. Next identify minimal evidence forcing a split, including non-field evidence.

From Slot set E here and run bash "$E/replay.sh" with transfer139, midpoint174 and history118 cache folders in order. Stage run once, wrapper syntax checked. Evidence b4eb32bb55c1e5cc68fa91e5f79041cc5765c60cfaa0602bacfffcbc55ba73a6.
