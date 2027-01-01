# Can the same checkout charge two different prices?

Run `python3 -B order.py --out order.json` in the experiment directory on a remote runner. Use a fresh output filename. The experiment uses Python 3.9+ and SQLite. It never connects to a service. The built-in assertions check the expected counterexamples and controls.

## What to show the developer

> Member 1 pays 80 cents after A → B → C and 100 cents after A → C → B. Both finish with the basic plan and approval. C applies a discount only if both conditions are already true. The final migration files are identical. Replaying B and C before A would miss the difference.

This is a constructed trap. A sets plan to basic. B approves the account. C grants a discount only to approved basic accounts. All three **pairs** commute on the supplied initial database. On the full batch, four of the six possible orders miss the discount. The price difference first becomes visible by swapping B and C **after** A. A blanket pairwise guarantee fails because prior operations can enable a later step's precondition.

A useful next experiment would replay sibling pairs on selected intermediate states, including states that activate a previously unused SQL predicate. Show one smallest differing row and the shortest known prefix that makes the pair disagree. Ask the developer which price is correct. Matching the clean installation supplies a comparison, not a business rule.

## Reading the archive

Every run starts from an independent seeded database. A fresh connection applies the next visible source snapshot and a persistent ledger prevents a migration from running twice. A direct installation sees all scripts in filename order. A split rollout sees one or more sibling snapshots first, then the same full set. The last snapshot digest covers filenames and raw SQL. Paths are compared by application-defined queries. SQL rejection is a distinct result.

- **reprice** has a price difference. The same scripts on **no_legacy** show no difference because the relevant account is absent.
- **archive** permanently loses the original note from the resulting business tables in one direction. A row-count comparison would miss the missing content.
- **retire_inbox** rejects the copy step after its source table is dropped.
- **separate_rows** and **additive** commute despite shared tables. **unordered_labels** changes insertion order, which the fixture explicitly treats as irrelevant.
- **three_way** and **pair_checks** expose the order trap above.

The experiment tests a hypothesis in the December 15 field research, adding pairwise falsification. It proves properties of these synthetic scripts and specified domain queries only. A production migration framework may reject out-of-order execution. The direct and split rollout model must be checked against a project's real runner and deployment policy before drawing an inference. No Vepo, service lease or Git implementation is exercised here. Ordinary Git and CI can replay the same scenarios. The potential Vepo advantage is enumerating candidate sibling and intermediate states automatically, then showing an actionable witness before a developer lands any change.
