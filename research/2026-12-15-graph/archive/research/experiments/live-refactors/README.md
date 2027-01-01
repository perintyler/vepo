# Keep a migration active

An agent renames lookup to find. Another agent adds a new call after the rename began. Propose the missing migration without changing the author's ref.

## What the probe checks

Replay a rename on an actual Vepo sibling and compare the output with ordinary composition. TypeScript must resolve a named value import to the approved export in a/api.ts. The unrelated b/api.ts uses exactly the same import spelling. Both consumers run before and after the proposal.

The adapter requires one direct function implementation under a fixed compiler configuration. It rejects concurrent provider edits, ambient declarations of the target function and any other provider identifier named `lookup` or `find`. This conservative rule catches a rename that would shadow a global `find` even when both versions compile. It can also reject harmless references. The planner checks the supplied base, sibling and composed maps against the five fixture filenames. The reader requests those files explicitly and assumes the repository has no others. Proposals can change only files whose composed text still matches the sibling.

The compiler checks static imports and their bindings before and after rewriting. The probe refuses diagnostic suppression markers, a missing member alongside `lookup`, and aliases or type-only imports of the original function. Only named imports and direct exports are supported. The probe rejects import assignments, namespace imports, re-exports, dynamic import syntax and identifiers such as `require` anywhere in the supplied sources. This can reject unrelated code. A regression compiles and runs both sides of an unsafe rename with `import api = require("./api")`. Reading the old property through a widened module object changes the result from `approved` to `approved changed`, so the planner declines the migration. Runtime comparisons cover fixture values only. The probe cannot generally detect reflection or prove runtime equivalence.

A second fixture starts with an empty module. If Vepo cannot project the composition, the result is `unknown`. A separate simulated projection tests the planner's readable path. All proposals live in temporary repositories.

Use Git, Vepo, Node.js and TypeScript 5.9.3. Install the compiler outside the checkout if needed. Run from the workspace root.

```sh
npm install --prefix "$HOME/.cache/vepo/experiment-deps" --no-audit --no-fund --ignore-scripts typescript@5.9.3
export NODE_PATH="$HOME/.cache/vepo/experiment-deps/node_modules"
node research/experiments/live-refactors/probe.cjs
```

## Next implementation step

Add compiler-backed handling for re-exports and user-defined project resolution before broadening the supported migration.

Start with [`compose_resolved`](../../../crates/vepo-direct/src/lib.rs). See the [research notes](../../10-experiments-across-deltas.md) for the other experiments.
