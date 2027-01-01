import RelativeOptimum
namespace Envelope
namespace Hyperedge
open FixedLoss PairOracle
variable {Q R X : Type} {f : Nat → Q → R} {A : Nat → X → Prop}
  {S T : Nat → Prop} {m e k i j : Nat} {ps : List Pair} {xs : Word}

open Conflicts Matching

def Formula (m : Nat) (A : Nat → X → Prop) (k : Nat) :=
  (∀ i, Scalar.privateID m i → ∃ y, A i y) ∧
  ∃ xs : Word, xs.Nodup ∧ Classes.Inside m xs ∧ Compatible A (omitted m xs) ∧
    ∃ n, Pairs (relation m A xs) (double m A xs) xs n ∧
      (∀ q, Pairs (relation m A xs) (double m A xs) xs q → q≤n) ∧
      price xs.length (forced (double m A xs) xs) n ≤ k

theorem matching (m k : Nat) (A : Nat → X → Prop) :
    (∃ qs, Valid m A (Target.observe m) qs 1 ∧ qs.length≤k) ↔ Formula m A k := by
  rw [Hyperedge.optimum]
  constructor
  · rintro ⟨u,xs,d,s,b,t⟩
    obtain ⟨n,h,v⟩ := Matching.maximum (relation m A xs) (double m A xs) d
    exact ⟨u,xs,d,s,b,n,h,v,(Matching.formula d h v k).mp t⟩
  rintro ⟨u,xs,d,s,b,n,h,v,t⟩
  exact ⟨u,xs,d,s,b,(Matching.formula d h v k).mpr t⟩

#print axioms matching
end Hyperedge
end Envelope
