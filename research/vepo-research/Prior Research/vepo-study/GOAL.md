# Goal — Discover and increase the amount of independent productive intelligence a software system can absorb

Use Vepo to improve Vepo. Determine whether engineering progress can scale with the structure of the genuinely distinct work, even as the number of agents, alternatives and possible repository states grows exponentially. Develop a mathematical account, build working algorithms, and try to falsify both on real engineering tasks. Change the architecture of Vepo itself where the evidence shows that doing so would make subsequent improvements cheaper.

## Run three independent initiatives in parallel

1. **Measure and increase independence.** Instrument real contributions, computations, reviews, repairs and integration decisions. Construct a time-varying interaction hypergraph. Distinguish observed interactions, declared dependencies and hypotheses. Measure invalidation, coordination, interaction density, bottlenecks and marginal cost per accepted change. Have independent agents propose competing architectural transformations. Replay representative changes against each and test the strongest candidates prospectively.
2. **Discover the algebra of Vepo.** Define states, partial transformations, ancestry, composition, conflicts, reversibility and observations precisely. Distinguish source equality, equality under a verifier and equivalence in future contexts. Derive conditions under which transformations can be reordered, factored or eliminated. Build executable law tests, seek minimal counterexamples in real Vepo, and turn the strongest defensible result into an optimization or correctness improvement.
3. **Explore the repository as a multidimensional space.** Represent alternative and dependent contributions as choices. Develop algorithms that exploit locality, structural sharing, symmetry, separators and constraints. Find useful compatible alternatives and the next most informative check without materializing every combination. Compare with exhaustive small oracles and the existing queue, watcher and failure-isolation approaches. Include higher-order failures, repairs, unknowns, target movement and divergent changes. Never infer a universal incompatibility from one failed candidate.

## Make them one experiment

Use the observed graph to choose where to look. Use the algebra to establish which work can safely be shared or omitted. Use the search results to select interventions, including changes to Vepo's architecture. Rebuild the graph after each intervention. Try to predict where the next contribution will cause expensive coordination, then test that prediction on withheld work.

Run at least two successive development waves in which verified improvements from one wave are used by the next. Compare against a pinned unchanged runner and comparable task sets. Include a control where the graph predicts little reuse. Keep independent validators and blind reviewers separate from authors. Preserve zero-checkout authoring, exact revision binding, fail-closed virtual execution, isolation and recovery.

## Decide what counts before measuring

Predeclare useful units of functionality, their acceptance criteria, weight and independent held-out checks. Count accepted work once. Charge all alternatives, abandoned work, retries, review, integration, inference and verification to the experiment. Record model usage, CPU, memory, storage, wall time, and active human attention separately. Do not silently convert missing data to zero. Compare accepted functionality under matched budgets. For a single efficiency ratio, predeclare conversion weights, show the underlying resource vector and test sensitivity to the weights.

Test whether adding productive authors increases independently verified progress under fixed resource limits, and whether Vepo's own improvements increase that return across generations. Separate simulated clients from real authors. Report uncertainty, regressions, counterexamples, and limits of generalization. A credible negative result should change the next experiment.

## Execute and deliver

Use only GPT-6.2 Sol or Luna subagents. Maximize useful parallelism through independent guarded Vepo Deltas. Start by inspecting the three existing pilot Deltas and their reports. Preserve them and fork new lines for competing implementations. Use Code Mode to continuously compose, test and audit. Follow Slot instructions. Use disposable fixtures, no local performance benchmarks, and no paid compute without separate authorization. Continue correctness, offline analysis and implementation while measurement gates are outstanding.

Deliver an executable research record, reproducible evidence linked to exact revisions, the simplest independently verified winning improvements in review-ready form, and a clear answer to what limits productive parallelism and how much of that limit we changed. Do not claim a gain that the evidence cannot support.

## Starting points

- Local Git 68ced4d352457ef5aaa01f86e7adf314d6c07bf2, Vepo ci66-safe at 77bcac46f2ed2704e4f0cea70e892d2da746d05902c27b40c24b80db6e8004b9. Check current main and saved heads before using them.
- Independent pilots three.psur2dmR-independence, three.psur2dmR-algebra and three.psur2dmR-space. Their working directories are independence/, algebra/ and space/ beside this file. Check live agent status and saved revisions before treating a pilot as finished.
- Failure-isolation prototype ci66-isolation-011156 at 44efe0a0e9b324689ccc3d93c08eca5cd72f30995d46e459aa718ace38493ad5 is a separate experimental comparison.
