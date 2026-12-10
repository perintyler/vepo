# 03 — Tree-sitter Diff-Lifter Spike (Lifting Raw POSIX Edits into Semantic Ops)

> **Hypothesis tested:** Can `vepo` let *stock* coding agents (`claude`, `codex`, `prettier`, `sed`) write raw POSIX files and still automatically **lift** those edits into commutative Tier-1 semantic operations—without requiring custom agent edit tools?

---

## Experimental Setup

- **Target file:** `/Users/tyler/repos/barry/sdk/src/bounds/merge-bounds.ts` (`9,985` bytes, `1` import, `16` top-level declarations).
- **Parser:** `tree-sitter` + `tree-sitter-typescript` (Python bindings).
- **Lifter design:** Parses `(base_bytes, edited_bytes)` into Concrete Syntax Trees (CSTs) and emits:
  - **Tier 1 (Structural, commutative):** `add_import`, `remove_import`, `add_decl`, `remove_decl`, `replace_decl` (keyed by symbol name, not line numbers).
  - **Tier 3 (Fallback):** `raw_blob` whenever `root_node.has_error == True` or unclassifiable top-level trivia changes occur.

---

## Results (7 Torture Cases)

| Test Case | Result | Details |
|---|---|---|
| **1. Parallel fn + import edits** (`mergeBounds`+`alpha` vs `mergeNetwork`+`beta`) | **PASS** | Auto-lifted 2 ops each → composed with **0 conflicts** → projected cleanly in **6.25 ms** |
| **2. Parallel EOF helpers** (`helperA` vs `helperB`) | **PASS** | Auto-lifted as `add_decl` → **0 conflicts** (where `diff3` conflicts) |
| **3. Top-level JSDoc vs fn body** | **EDGE CASE CAUGHT** | Fell back to Tier 3 (`raw_blob`) → caused conflict with `replace_decl(mergeBounds)` |
| **4. True conflict** (both edit `mergeBounds`) | **PASS** | Detected as structured conflict on `decl:mergeBounds` (0 disk corruption) |
| **5. Broken mid-edit syntax** (unclosed `{`) | **PASS** | Detected `has_error` → graceful Tier-3 fallback, byte-for-byte round-trip |
| **6. Multi-op single edit** (edit `mergeBounds` + add `FooConfig`) | **PASS** | Cleanly split into `[replace_decl(mergeBounds), add_decl(FooConfig)]` |
| **7. Throughput (50× parse + lift)** | **1.38 ms / file** | `69.1 ms` total for 50 cycles — negligible overhead |

---

## Key Takeaways

### 1. Stock Agents Don't Need Custom Edit Tools to Get Semantic Deltas
Lifting raw POSIX writes into commutative Tier-1 operations takes **~1.4 ms per file**. That means `vepo` can treat **both** direct API edits *and* stock POSIX CLI writes (`claude`, `prettier`, `codemods`) uniformly: every write becomes a clean, composable Delta.

### 2. Real Edge Case Caught: Leading Trivia & Attached Comments
In Tree-sitter grammars, JSDoc / docstrings (`/** ... */`) immediately preceding a declaration are **sibling `comment` nodes**, not children of the declaration node.
- **Design implication:** Any production lifter must bind contiguous leading comments to their following declaration (e.g. `decl:mergeBounds#doc` vs `decl:mergeBounds#body`). That both eliminates spurious Tier-3 fallbacks *and* lets a doc-edit commute with a body-edit!

### 3. Other Structural Limits to Account For
- **Order-sensitive top-level statements** (e.g. Python module-level scripts, C forward declarations, JS side-effectful `const` init order): `add_decl` can only commute safely when declarations are independent; otherwise order must be preserved or flagged.
- **Duplicate/merged imports from the same module:** Two agents adding different named imports from the *same* module (`import { a } from "./x"` vs `import { b } from "./x"`) should key on `(module, imported_symbol)` and merge import specifiers rather than emitting duplicate import lines.
- **Non-code files (JSON, YAML, TOML, Markdown):** Require tiny format-specific lifters (e.g. JSON key-path ops for `package.json`, where parallel agents frequently add different scripts or dependencies!) with Tier-2/3 fallback for everything else.
