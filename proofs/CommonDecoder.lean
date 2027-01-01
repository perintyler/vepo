import CommonBudget
namespace Envelope
namespace CommonList
open Histogram Occupancy.Batch
variable {Q R X : Type} {F G : Nat → X} {m i j : Nat}

def Uniform (m : Nat) (f : Nat → Q → R) (S : (Nat → X) → Prop) (qs : List Q) :=
  ∃ decode : List (Option R) → X, ∀ G, S G → ∀ i, Scalar.privateID m i →
    ∀ w, FixedLoss.Seen (f i) qs w 1 → decode w=G i

theorem uniform (F : Nat → X) (m : Nat) (f : Nat → Q → R) (qs : List Q) :
    Uniform m f (Orbit m F) qs ↔ ¬Varies m F := by
  constructor
  · rintro ⟨d,u⟩ ⟨i,p,j,q,t⟩
    have s : ∃ w, FixedLoss.Seen (f i) qs w 1 := by
      clear u
      induction qs with
      | nil => exact ⟨_,.nil⟩
      | cons a qs ih => obtain ⟨_,g⟩ := ih;exact ⟨_,.ok rfl g⟩
    obtain ⟨w,b⟩ := s
    have a := u F (List.Perm.refl _) i p w b
    have c := u _ (exchanged F p q (by grind)) i p w b
    simp only [swap,ite_true] at c
    exact t (a.symm.trans c)
  intro h
  by_cases v : ∃ i, Scalar.privateID m i
  · obtain ⟨i,p⟩ := v
    refine ⟨fun _ => F i,fun G r j t _ _ => ?_⟩
    have y : G j ∈ outputs m G := List.mem_map_of_mem (PrivateQuery.listed.mpr t)
    obtain ⟨a,b,e⟩ := List.mem_map.mp (List.Perm.mem_iff r |>.mpr y)
    rw [← e]
    exact Classical.byContradiction (fun z => h ⟨i,p,a,PrivateQuery.listed.mp b,z⟩)
  exact ⟨fun _ => F 0,fun _ _ i b => False.elim (v ⟨i,b⟩)⟩

theorem samePrice [DecidableEq X] (h : Forecast m F G) :
    cost (outputs m F)=cost (outputs m G) := by
  have u (F : Nat → X) : Bounded (outputs m F) m := fun _ _ =>
    Nat.le_trans List.count_le_length (by simp [outputs,PrivateQuery.labels])
  have e : (outputs m F).length=(outputs m G).length := by simp [outputs]
  exact Occupancy.Price.stable (u F) (u G) e (F 0)
    ((tableLaw (u F) (u G) e).mp (fun b _ => h b))

theorem constant [DecidableEq X] (h : ¬Varies m F) :
    Works m (Target.observe m) (Forecast m F) [] := by
  obtain ⟨d,u⟩ := (uniform F m (Target.observe m) []).mpr h
  have a : cost (outputs m F) ≤ 0 := (Histogram.optimum _ _ _).mp
    ⟨[],⟨d,u F (List.Perm.refl _)⟩,Nat.le_refl _⟩
  intro G g
  rw [samePrice g] at a
  obtain ⟨qs,q,l⟩ := (Histogram.optimum _ _ _).mpr a
  have : qs=[] := List.eq_nil_of_length_eq_zero (by omega)
  exact this ▸ q

#print axioms uniform
#print axioms constant
end CommonList
end Envelope
