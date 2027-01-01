import RepairEssential
namespace Shared
namespace Schedule
namespace Repair
open Profiles.Linear Deficit
open scoped Classical
variable {X S : Type} {fs gs : List (Feature X)} {p q t : X → Prop} {x : X} {xs : List X} {k : Nat}

theorem terminal (a : allowed q xs) :
    enough fs p q xs ↔ ∀ x, q x → ¬fresh fs (addRows p xs) x := by
  have l (x) (h : addRows p xs x) : unionRows p q x := Or.imp_right (a x) h
  unfold enough
  rw [(rows l fs).2]
  constructor
  · rintro e x m ⟨_,b,v,h⟩
    exact h (e _ b v x (Or.inr m))
  intro e f b v x m
  rcases m with h|w
  · exact v x (Or.inl h)
  exact Classical.byContradiction (fun n => e x w ⟨_,b,v,n⟩)

theorem bound (fs : List (Feature X)) (p q : X → Prop) (k : Nat) :
    (∃ xs, allowed q xs ∧ xs.length≤k ∧ separates (addRows p xs) fs) ↔
      separates (unionRows p q) fs ∧ gap p fs≤k := by
  constructor
  · rintro ⟨xs,a,n,b⟩
    have v : separates (unionRows p q) fs :=
      fun _ h u => b _ h (fun x m => u _ (Or.imp_right (a x) m))
    refine ⟨v,?_⟩
    have e := (restrictLaw _ _).mpr b
    have := (budget p xs fs).1
    unfold gap
    omega
  rintro ⟨v,l⟩
  obtain ⟨xs,a,g,b⟩ := saturate fs p q
  have w := (minimal b).2.mpr g
  have t := (restrictLaw _ _).mpr v
  unfold need at w
  unfold enough at b
  rw [t] at b w
  exact ⟨_,a,w.symm ▸ l,(restrictLaw _ _).mp b⟩

#print axioms terminal
#print axioms bound
end Repair
end Schedule
end Shared
