# 02 — Delta Representation & Split-Plane Write-Back

> **Hypotheses tested:**
> 1. Why do `.patch` files / `diff3` fail under parallel agent edits, and what minimal Delta primitive beats both raw patches and brittle AST-only formats?
> 2. When real commands run inside a Virtual Checkout, how do we cleanly separate intentional source mutations from derived build/test artifacts?

---

## Part A: Empirical Torture Test (Unified Diffs vs. Tiered Semantic Deltas)

We tested 5 real-world multi-agent edit scenarios against `sdk/src/bounds/merge-bounds.ts` in the 42-package TypeScript monorepo:

| Scenario | Standard `git apply` / `diff3` | Tiered Semantic Delta Prototype |
|---|---|---|
| **1a. Far header drift** (+20 lines at top of file) | PASS | PASS |
| **1b. Adjacent context drift** (JSDoc added right above edited fn) | **FAIL** (`patch failed`) | **PASS** (symbol-anchored) |
| **2. Parallel EOF additions** (Agent A adds `helperA`, Agent B adds `helperB`) | **CONFLICT** (false positive) | **PASS** (0 conflicts, commutative) |
| **3. Parallel import additions** (Agent A adds `alpha`, Agent B adds `beta`) | **CONFLICT** (false positive) | **PASS** (0 conflicts, commutative) |
| **4. True conflict** (Both modify `mergeBounds` differently) | DETECTED (injects `<<<<<<<` to disk) | **DETECTED** (first-class Conflict object, 0 disk corruption) |
| **5. Broken mid-edit syntax** (unclosed `{` during agent iteration) | PASS | **PASS** (graceful fallback to content-addressed blob/span) |

### Key Insight 1: Commutative Collection Ops Eliminate Most Parallel Agent Conflicts
Most false-positive conflicts between parallel coding agents happen in **unordered collections**:
- Import blocks (`add_import`)
- Top-level declarations (`append_decl` / `add_export`)
- Test suites (`add_test`), config/JSON keys, route tables

Representing edits to these as **commutative set/collection operations** rather than line-range splices makes `ΔA ⊕ ΔB == ΔB ⊕ ΔA` with zero conflict markers.

### Key Insight 2: Tiered Fallback Solves the "Pure AST Trap"
Real-world AST merge tools (like Mergiraf) abort when a file has mid-edit syntax errors or isn't a supported language (lockfiles, YAML, SQL, Markdown, binaries).
A **Tiered Delta** avoids this by carrying **three tiers** inside one uniform operation log:
1. **Tier 1 — Commutative Structural Ops** (when parseable via Tree-sitter): `add_import`, `append_decl`, `replace_symbol`, `rename_symbol`, `move_file`.
2. **Tier 2 — Anchored Hunk / Span Ops** (for non-code text or unparseable fragments): content-addressed anchor + replacement.
3. **Tier 3 — Content-Addressed Blob / File Ops** (for broken mid-edit snapshots, binaries, new files, deletes): exact `(path, blob_hash)`.

### Key Insight 3: Syntactic Composition Still Needs Execution Verification
Even a perfect semantic merge can have **false negatives** (e.g., Agent A removes/renames `mergeNetwork`, Agent B adds a caller to `mergeNetwork`—zero syntactic conflict, broken build).
This proves why **Delta Algebra** and **Fast Virtual Checkouts** belong in the *same* primitive: composing `ΔA ⊕ ΔB` in memory and immediately projecting it onto a ~3 ms Warm Skeleton to run `tsc` / `vitest` closes the loop.

---

## Part B: Split-Plane Write-Back (Source vs. Artifacts)

When a command executes inside a Virtual Checkout (`vitest`, `tsc`, `prettier --write`, `cargo test`, or a stock agent CLI like `claude`), writes fall into **two fundamentally different planes**:

1. **Source Plane (Intentional Mutations):**
   - Edits to tracked files or non-ignored new files (e.g., `src/`, `tests/`, formatters, codemods, `prisma generate`).
   - **Action on command exit:** Diffed against the projected pre-run state and **lifted back into the Delta** as new operations (upgraded to Tier 1 semantic ops where parseable).
2. **Artifact Plane (Derived / Ephemeral Outputs):**
   - Ignored/cache paths (`.gitignore` + ecosystem rules: `node_modules/.vite`, `node_modules/.cache`, `dist/`, `target/`, `.pytest_cache/`, `*.tsbuildinfo`).
   - **Action on command exit:** **Never** pollutes the Delta. Instead, either discarded (ephemeral test cache) or retained in a **per-Delta artifact overlay** keyed by `(base_commit, delta_hash)` so cross-package builds (like `sdk/dist` imported by `engine/core`) stay warm across turns.

---

## Emerging Architecture Hypothesis (Not Yet Locked)

Our experiments point toward a clean, two-interface standalone primitive:

```text
                  ┌──────────────────────────────────┐
                  │         vepo Delta Store         │
                  │  (SQLite + CAS blobs + Op Log)   │
                  │  • Base-agnostic Tiered Ops      │
                  │  • Algebraic compose(ΔA, ΔB)     │
                  │  • First-class Conflict objects  │
                  │  • O(1) fork / rewind / bisect   │
                  └────────────────┬─────────────────┘
                                   │
             ┌─────────────────────┴─────────────────────┐
             ▼                                           ▼
   Direct Mode (0-checkout)                   Projected Mode (POSIX)
   • read / grep / glob / edit                • Pluggable Projector:
   • shared Base index + Δ overlay              - macOS: Warm Skeleton + Shallow deps + sandbox-exec
   • CLI / SDK / MCP                            - Linux/VM: kernel overlayfs + mount/net namespaces
                                              • Split-plane write-back (Source → Δ, Artifacts → Cache)
```

## Next Research Questions to Validate

1. **Linux / MicroVM `overlayfs` Benchmark:** Measure actual cold-mount + `vitest` + canonical-path latency inside a Linux VM (e.g. OrbStack / Lima / `Virtualization.framework`) to compare directly against our macOS Warm Skeleton numbers (`2.75 ms` warm / `3.7 s` cold).
2. **Non-JS Ecosystems:** Test the Warm Skeleton + Shallow Deps approach on a **Rust (`target/`)** and **Python (`.venv`)** repo to see where hardcoded absolute paths force Linux/VM namespaces vs. native macOS projection.
3. **Lifting POSIX Edits to Semantic Ops:** Prototype a Tree-sitter "diff-lifter" that takes any raw file edit (from `claude`, `prettier`, or `sed`) and automatically lifts it into commutative Tier 1 operations (`add_import`, `append_decl`, `replace_symbol`) with zero user effort.
