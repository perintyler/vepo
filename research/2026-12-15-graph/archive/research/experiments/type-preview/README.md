# Preview type errors across versions

Look for variable assignments that fail type checking only in a composition of a changed API and a new consumer. Serve source text from immutable views and keep semantic state separate.

## What the probe checks

Read four pinned Vepo views of a two-file project. Compare all diagnostics from a fresh TypeScript language service with a separate disk-backed compiler program. The probe derives 27 variants from the same change pair for 108 comparisons. Variants cover generated modules, repeated errors, different standard libraries and clean combinations.

Each variant uses a fixed source manifest and compiler settings with TypeScript 5.9.3. The probe checks static import bindings and enables side-effect import diagnostics. Missing libraries, unavailable or private exports, non-modules, diagnostic suppression markers and diagnostics other than TS2322 yield `unknown`.

The comparison tracks TS2322 errors at named variable declarations by file, enclosing named functions and variable name. Identical errors in different functions remain distinct. Duplicate site names, unsupported error locations, multiple diagnostics at one site and changed diagnostic text at an existing site yield `unknown`. A site counts as new only if it had no error in the base or either sibling. A rename can still look like a new site. An observation describes the four snapshots and cannot establish causality.

Use Git, Vepo, Node.js and TypeScript 5.9.3. Install the compiler outside the checkout if needed. Run from the workspace root.

```sh
npm install --prefix "$HOME/.cache/vepo/experiment-deps" --no-audit --no-fund --ignore-scripts typescript@5.9.3
export NODE_PATH="$HOME/.cache/vepo/experiment-deps/node_modules"
node research/experiments/type-preview/probe.cjs
```

## Next implementation step

Broaden project resolution and measure latency before sharing compiler state between views.

Start with [`VirtualView::for_delta`](../../../crates/vepo-direct/src/lib.rs). See the [research notes](../../10-experiments-across-deltas.md) for the other experiments.
