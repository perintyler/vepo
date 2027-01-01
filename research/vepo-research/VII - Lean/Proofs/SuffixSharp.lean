import SuffixRepeat
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

variable {c : Letter} {vs : List Nat} {n : Nat}

theorem unique (n : Nat) : (profiles n).Nodup := by
  induction n with
  | zero => simp [profiles]
  | succ n ih =>
    rw [profiles]
    apply List.pairwise_flatMap.mpr
    refine ⟨?_,List.Pairwise.imp ?_ ih⟩
    · intro l _
      change (choices l).Nodup
      simp [choices]
    intro a b d x p y q e
    simp only [choices,List.mem_cons,List.not_mem_nil,or_false] at p q
    grind

theorem rowLimit {rs : List (List Nat)} (h : rs.Nodup)
    (g : ∀ r∈rs, ∃ w, table t w=r) : rs.length≤2^t.length := by
  rw [← capacity]
  apply h.length_le_of_subset
  intro r m
  obtain ⟨w,rfl⟩ := g r m
  exact fits _ _

theorem sharp :
    (∃ rs : List (List Nat), rs.Nodup ∧ rs.length=2^t.length ∧
      ∀ r∈rs, ∃ w, table t w=r) ↔ t.Nodup := by
  constructor
  · rintro ⟨rs,h,l,g⟩
    apply allLaw.mp
    intro v m
    apply g
    apply Classical.byContradiction
    intro q
    have s : v::rs⊆profiles t.length := by
      intro x a
      rcases List.mem_cons.mp a with rfl|b
      · exact m
      obtain ⟨w,rfl⟩ := g x b
      exact fits _ _
    have k := (List.nodup_cons.mpr ⟨q,h⟩).length_le_of_subset s
    rw [List.length_cons,capacity] at k
    omega
  intro h
  exact ⟨_,unique _,capacity _,allLaw.mpr h⟩

#print axioms sharp
end Residual
end Alignment
end CutModel
