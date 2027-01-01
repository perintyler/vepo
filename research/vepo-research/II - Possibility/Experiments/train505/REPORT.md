# Conditional training over the whole file product

Private 7d298719b9250ceedb91f3ca19c1974fad35cf40e7ff7b1b49cfc11299ef6a66. Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b to d6036f206787580a4b0f6d8548b43e1579589ecf. From the assigned Slot on this revision, set E here and run bash "$E/replay.sh". Uses local Vepo projection and verified grammar archives. Verified replay. Uses coupled501. Uniform 2^151 assignments, each queried by its own lexical profile. Fix one first position per length. On empty dictionaries do no work. Otherwise choose continuation by length, position, observed byte and the class's exact compatible keyset. Distinct contexts may use distinct continuations. No enforcement of shared storage, runtime update or binary size.

|Training information|Actual expected probes above best local index|If only trained root choices retained|
|---|---:|---:|
|Correct joint distribution|0|0|
|Mean profile independent of dictionary|9695/1024|47/8|
|Newer profile|19315/512|89/4|
|Joint with raw local provider flags additionally visible|−21/1024|outside class|

Exact local optimum 235302427/1024. Among programs tied for best independent training cost 228189413/1024, even the most favorable incurs 117656061/512 on actual mixtures. Thus the selected program underestimates its expected cost by 7122709/1024, much more than the 9695/1024 penalty for choosing it. These differ because covariance affects compulsory positive and first-probe costs too. The raw local benefit occurs only at length six. Neither speed nor real traffic is modeled.

For a first-byte class enumerate its provider assignments, grouping by compatible keyset. An outside flag contributes its mean to the query count. Inside the class take the sum of each query's affine counts over each group with correct probability. Minimize using coupled501's negative recurrence on these weights. Conditioning on raw scope values uses singleton groups. Classes need no independence since expectation adds and each local tree can be chosen separately. Empty compatibles need no continuation. Compute common first-probe mass by subtracting all providers absent, a single cube or impossible. For each positive pay the remaining length by subtracting the cube where its literal disjunction fails. Jointly minimize training and evaluation costs lexicographically at all choices including roots, using the union of profile supports. Sol checked the argument and the need to use expected totals. Related to [value of information](https://arxiv.org/abs/1401.3474).

41821 nonempty negative contexts, 20512660 observation charges, 2654896 option visits and 2603201 arcs beyond construction. 250 tiny full policy tests check all three roots and both modes, including empty dictionaries and ties. First position and continuation both matter.

Next determine the exact value of observing any one additional file flag across all lengths. Avoid 302 builds using simultaneous conditional cost vectors.

Evidence b675b5c758db6fa9ae0f3eb3a44518fa285f065662782a302f1eea8e56ab7fed.
