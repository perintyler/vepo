# Lean 4 Proofs

Machine-checked Lean 4 proofs (`leanprover/lean4:v4.37.1`, `Std` only, zero `sorry`, zero `admit`, zero custom axioms) formalizing the abstract combinatorics behind `vepo`'s DAG ancestry/LCA certificates, observer traces, cut models, occupancy bounds, and cache policies.

## Checking a proof

With Lean `v4.37.1` installed (see [`lean-toolchain`](lean-toolchain)):

```sh
LEAN_PATH=proofs lean -DwarningAsError=true proofs/History.lean
```

Note: these proofs verify the abstract mathematical models rather than extracted Rust code.
