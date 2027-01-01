import PairWindows
import TwoLabels
namespace Windows
open Obstructions Resident

variable {Q : Type} {D : Q → Q → Prop} {A : Q → Nat → Prop}
  {g k : Nat} {w : Nat → Nat}

def Backups (D : Q → Q → Prop) (A : Q → Nat → Prop) (k g : Nat) (w : Nat → Nat) :=
  ∃ (t : Fin g → Q → Nat) (seat : Fin g → Nat → Nat),
    (∀ a, Plan D A k (t a)) ∧
    (∀ a q, seat a (t a q) < w (t a q)) ∧
    ∀ a b p q, t a p = t b q → seat a (t a p) = seat b (t b q) → a=b

theorem packing :
    Backups D A k g w ↔ Packs (success D A k) w k g := by
  constructor
  · rintro ⟨t,s,h,b,d⟩
    refine ⟨fun a i => ¬ ∃ q, t a q=i,s,fun a => ⟨t a,(h a).1,fun q =>
      ⟨((h a).2 q).1,((h a).2 q).2,fun n => n ⟨q,rfl⟩⟩⟩,?_,?_⟩
    · intro a i _ n
      obtain ⟨q,rfl⟩ := Classical.byContradiction n
      exact b a q
    · intro a c i _ u v e
      obtain ⟨p,rfl⟩ := Classical.byContradiction u
      obtain ⟨q,z⟩ := Classical.byContradiction v
      exact d a c p q z.symm (by rwa [z])
  · rintro ⟨e,s,h,b,d⟩
    let t a := Classical.choose (h a)
    have p (a : Fin g) : Plan D (erase A (e a)) k (t a) := Classical.choose_spec (h a)
    refine ⟨t,s,fun a => ⟨(p a).1,fun q =>
      ⟨((p a).2 q).1,((p a).2 q).2.1⟩⟩,
      fun a q => b a _ ((p a).2 q).1 ((p a).2 q).2.2,?_⟩
    intro a c x y eq u
    exact d a c _ ((p a).2 x).1 ((p a).2 x).2.2
      (by rw [eq];exact ((p c).2 y).2.2) (by rwa [← eq] at u)

theorem cut {p q : Q} (d : D p q) : ¬ success D A k (window A k p q) := by
  intro h
  obtain ⟨_,u,v⟩ := needed h p q d
  exact v u

theorem simple (o : Order D) (ints : ∀ q, Interval k (A q)) :
    Simple (success D A k) k := by
  intro e l
  rw [hit o ints] at l
  obtain ⟨p,u⟩ := Classical.not_forall.mp l
  obtain ⟨q,v⟩ := Classical.not_forall.mp u
  obtain ⟨d,m⟩ := Classical.not_imp.mp v
  exact ⟨window A k p q,fun i _ b => Classical.byContradiction (fun y => m ⟨i,b,y⟩),
    span p q,cut d⟩

theorem equality (o : Order D) (ints : ∀ q, Interval k (A q)) :
    Backups D A k g w ↔ Robust (success D A k) w k g := by
  rw [packing]
  exact ⟨upper stable,fun h => allocate (cyclic (simple o ints) h)⟩

theorem check (o : Order D) (ints : ∀ q, Interval k (A q)) :
    Backups D A k g w ↔ ∀ p q, D p q → g ≤ cost w (window A k p q) k := by
  rw [equality o ints]
  constructor
  · intro h p q d
    exact Nat.le_of_not_gt (fun b => cut d (h _ b))
  · intro ok e l
    apply (hit o ints).mpr
    intro p q d
    apply Classical.byContradiction
    intro no
    have h (i : Nat) (m : window A k p q i) : e i :=
      Classical.byContradiction (fun u => no ⟨i,m,u⟩)
    exact Nat.not_le.mpr l (Nat.le_trans (ok p q d) (cheaper w h))

#print axioms packing
#print axioms simple
#print axioms equality
#print axioms check
end Windows
