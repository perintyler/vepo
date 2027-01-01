import CountSolver
namespace Counts
namespace Dual
variable {α : Type} {x : α} {xs : List α} {ps : System α} {p q : Rule α} {ys zs : List Nat}

inductive Derived (ps : System α) : Rule α → Prop
  | given {p : Rule α} : p ∈ ps → Derived ps p
  | mix {p q : Rule α} (a b : Nat) : Derived ps p → Derived ps q → Derived ps (blend p q a b)

def Bad (xs : List α) (p : Rule α) := 0 < p.demand ∧ ∀ x ∈ xs, p.coeff x ≤ 0

theorem liftRow (e : p ∈ project x ps) : Derived ps p ∧ p.coeff x ≤ 0 := by
  simp only [project,List.mem_append,List.mem_filter,decide_eq_true_eq,
    List.mem_flatMap,List.mem_map] at e
  rcases e with ⟨t,c⟩|⟨a,⟨t,c⟩,b,⟨u,h⟩,rfl⟩
  · exact ⟨.given t,c⟩
  refine ⟨.mix _ _ (.given t) (.given u),?_⟩
  simp only [cancel,blend,Int.toNat_of_nonneg (show 0 ≤ -b.coeff x by omega),
    Int.toNat_of_nonneg (show 0 ≤ a.coeff x by omega)]
  grind

theorem liftProof (e : Derived (project x ps) p) : Derived ps p ∧ p.coeff x ≤ 0 := by
  induction e with
  | given t => exact liftRow t
  | mix a b _ _ i j =>
    refine ⟨.mix a b i.1 j.1,?_⟩
    have := Int.mul_le_mul_of_nonneg_left i.2 (Int.natCast_nonneg a)
    have := Int.mul_le_mul_of_nonneg_left j.2 (Int.natCast_nonneg b)
    simp only [blend]
    grind

theorem contradiction (e : solve xs ps = none) : ∃ p, Derived ps p ∧ Bad xs p := by
  induction xs generalizing ps with
  | nil =>
    simp [solve,List.all_eq_true] at e
    obtain ⟨p,h,t⟩ := e
    exact ⟨p,.given h,by simp [Bad];omega⟩
  | cons x xs ih =>
    rw [solve,Option.map_eq_none_iff] at e
    obtain ⟨p,t,l,b⟩ := ih e
    obtain ⟨d,g⟩ := liftProof t
    exact ⟨p,d,l,by simp only [List.forall_mem_cons];exact ⟨g,b⟩⟩

#print axioms contradiction
end Dual
end Counts
