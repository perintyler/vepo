import NumberCount
namespace Cache
namespace Numbering
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare Cache.Support Cache.Recode
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {J : Type} {ts : List (List (Event X E))} {eq : X → X → Bool}
  {x y : X} {r : X → J}

open Classical in
noncomputable def diversity (ts : List (List (Event X E))) (f : X → K) :=
  (used (hits ts) f).length + if Extra ts f then 1 else 0

theorem count (a : Exact ts f eq) :
    (used (entries ts) (number ts eq)).length=diversity ts f := by
  classical
  have n : (used (hits ts) (number ts eq)).length=(used (hits ts) f).length :=
    equalCount (fun _ p _ q => sameNumber a q (included p))
  unfold diversity
  rw [← n]
  by_cases h : Extra ts f
  · rw [ite_eq_left h,← List.length_cons (a:=(hits ts).length)]
    have z := List.nodup_cons.mpr (And.intro (outside a) (Holding.unique _))
    apply Nat.le_antisymm
    · apply List.Nodup.length_le_of_subset (Holding.unique _)
      intro k v
      rw [List.mem_cons,or_comm]
      exact (classes a).mp v |>.imp id And.left
    apply List.Nodup.length_le_of_subset z
    intro k v
    rcases List.mem_cons.mp v with y|y
    · exact (classes a).mpr (.inr ⟨y,h⟩)
    exact (classes a).mpr (.inl y)
  rw [ite_eq_right h,Nat.add_zero]
  apply Nat.le_antisymm
  · apply List.Nodup.length_le_of_subset (Holding.unique _)
    intro k v
    exact ((classes a).mp v).resolve_right (fun z => h z.2)
  exact List.Nodup.length_le_of_subset (Holding.unique _)
    (fun _ v => (classes a).mpr (.inl v))

theorem optimum (a : Exact ts f eq) (n : Nat) :
    (∃ (r : X → Nat) (labels : List Nat), Faithful (corpus ts) f r ∧
      (∀ x∈entries ts, r x∈labels) ∧ labels.length≤n) ↔ diversity ts f ≤ n := by
  constructor
  · rintro ⟨r,labels,b,c,d⟩
    rw [← count a]
    exact Nat.le_trans (smallest a b c) d
  intro h
  exact ⟨_,used (entries ts) (number ts eq),faithful a,
    fun x p => image.mpr ⟨x,p,rfl⟩,by rw [count a];exact h⟩

theorem minimumLabels (ts : List (List (Event X E))) (f : X → K) (n : Nat) :
    (∃ (r : X → Nat) (labels : List Nat), Faithful (corpus ts) f r ∧
      (∀ x∈entries ts, r x∈labels) ∧ labels.length≤n) ↔ diversity ts f ≤ n := by
  classical
  exact optimum (eq:=fun x y => decide (f y=f x))
    (fun _ _ _ _ => decide_eq_true_iff) n

#print axioms minimumLabels
#print axioms count
#print axioms optimum
end Numbering
end Cache
