# Integrity changes the migration problem

Thirteen of the sixteen combined143 optimum witnesses violate the existing whole-file lexical rule at one or more prefixes. Six pairs have no valid one-file-at-a-time order. This is about the exact line-based declaration and use index of EDIT_SEARCH.md. It is neither a type checker nor a build criterion. An observed violation of one witness need not rule out other optimal orders.

|Pair|Files|Finest groups|Largest mandatory group|Invalid prefixes|
|---|---:|---:|---:|---:|
|021|151|77|75|144|
|144|31|27|5|20|
|402|46|31|15|38|
|513|56|36|21|49|
|604|80|39|42|76|
|615|73|35|39|69|

## Exact reduction

Both endpoints have at most one provider per tracked name. Any duplicate can be excluded by two literals. A use key (name, path, exact line) observed at one endpoint has at most one allowed declaration signature unless exempt. Identical signatures identify the same file. Thus at most two file decisions determine compliance. For a use key observed at both endpoints its file always supplies the key, leaving at most two provider files. All-old and all-new satisfy every rule. Consequently every nontrivial forbidden pair is mixed, giving one implication. This argument applies also to unchanged files. A pair of clauses differing by opposite uses of the same file guard resolves to the provider condition. Verified equivalence of conjunctions by canonical ordered diagrams on all pairs.

Take edges from changed files to prerequisites. Valid masks are ideals of this preorder. Each strongly connected component must be imported as a unit, and a topological order of the quotient realizes every such unit separately. Hence components are the unique finest grouping, with the minimum possible maximum batch size. Legal schedules on the finest groups are linear extensions. Count by splitting residual comparability graphs into independent components and multiplying counts by the shuffle coefficient, otherwise deleting either a minimal or a maximal element, branching on whichever end has fewer candidates. This uses the component technique of [Kangas et al.](https://www.ijcai.org/Proceedings/16/Papers/092.pdf). On 021 there are 29201850157265588224 valid masks. The diagram construction used 75926 allocated nodes including terminals and 166367 Apply entries. Counting schedules separately used 213 subproblems, giving about 3.0013×10^100 schedules, a fraction 2.0672×10^−13 of 77!. These operation counts concern different tasks.

Sol integrity144 independently gave the reduction and a four-hunk obstruction. One change removes a declaration from A, another adds it in B. Two further changes relocate an identical use line within C. Masks 3 and 5 satisfy, their intersection 1 fails. Confirmed with real compiler alignment on the synthetic bytes. Thus applying the preorder reduction directly to independently chosen hunks is unsound. Tiny extension counts checked against permutations on 56 seeded graphs. Independent index_file projections checked every prefix of each combined143 witness and one topological group order per pair. These checks preserve declaration multiplicity, use exemptions and exact lines.

Private c9ab49c6815d1520402d184f59ef91b68f58f78c2a3af75c8e7a839b2c75d195. Same sixteen full Git pins in order_pairs.json. CPython 3.13.12. From Slot bash "$E/replay.sh" with E pointing at integrity144 and the four cache paths in combined143 order. Stages exercised separately, wrapper syntax checked. Evidence fdfea4ace5b57bade298f146c42d2f422fd73368c1231681108af92b42911808. Next minimize cache peak and total on the finest group quotient under precedence.
