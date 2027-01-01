import BudgetPairLaw
namespace Cache
namespace BudgetRange
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {A B D : Type} {R : Moves A K E} {T : Moves B K D}
  {i : A → Prop} {j : B → Prop} {c : Cap K} {w v : List K}
variable {lo hi d : K → Nat} {m : Nat}

def mass (d : K → Nat) (w : List K) := (w.map d).sum

open Classical in
noncomputable def diff (w v : List K) := w.filter (fun k => decide (k∉v))

open Classical in
noncomputable def inter (w v : List K) := w.filter (fun k => decide (k∈v))

theorem part {k : K} : k∈diff w v ↔ k∈w ∧ k∉v := by simp [diff]
theorem both {k : K} : k∈inter w v ↔ k∈w ∧ k∈v := by simp [inter]

theorem divide (d : K → Nat) (w v : List K) :
    mass d w=mass d (diff w v)+mass d (inter w v) := by
  classical
  induction w with
  | nil => simp [mass,diff,inter]
  | cons k w ih =>
    unfold mass diff inter at *
    by_cases h : k∈v <;> simp [h,ih] <;> omega

theorem monotone (h : ∀ k∈w, d k ≤ hi k) : mass d w ≤ mass hi w := by
  induction w with
  | nil => exact Nat.le_refl _
  | cons k w ih =>
    exact Nat.add_le_add (h k (by simp)) (ih (fun x l => h x (.tail _ l)))

theorem subMass (d : K → Nat) (a : v.Nodup) (b : w.Nodup) (u : w⊆v) :
    mass d w ≤ mass d v :=
  (shrink (src:=⟨v.length,mass d v,d⟩) ⟨a,Nat.le_refl _,Nat.le_refl _⟩ b u).2.2

theorem swap (d : K → Nat) (a : v.Nodup) (b : w.Nodup) :
    mass d (inter w v)=mass d (inter v w) := by
  apply Nat.le_antisymm
  · exact subMass d (a.filter _) (b.filter _) (fun _ z => both.mpr (both.mp z).symm)
  exact subMass d (b.filter _) (a.filter _) (fun _ z => both.mpr (both.mp z).symm)

theorem cancel (a : v.Nodup) (b : w.Nodup) :
    mass d w ≤ mass d v ↔ mass d (diff w v) ≤ mass d (diff v w) := by
  rw [divide d w v,divide d v w,swap d a b,Nat.add_le_add_iff_right]

#print axioms part
#print axioms both
#print axioms divide
#print axioms monotone
#print axioms subMass
#print axioms swap
#print axioms cancel
end BudgetRange
end Cache
